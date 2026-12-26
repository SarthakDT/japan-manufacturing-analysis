"""
Automation and ageing: the three questions set out in docs/automation-and-ageing.md.

    python src/automation_ageing.py

Writes metadata/automation_ageing.json, dashboard/data/ageing.csv and chart 11.
"""

import json
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from dataset import PROCESSED, PROJECT_ROOT, ensure_utf8_stdout, load_cells
from ess import AGE_BANDS
from viz_style import (AXIS, BLUE, INK_SECONDARY, ROMAJI, SURFACE, apply_style, source_note,
                       subtitle)

KEYS = ["prefecture_code", "industry_code"]
OLD = ["55-59", "60-64", "65-69", "70-74", "75-79", "80-84", "85+"]


def plants_30plus(edition: str) -> pd.DataFrame:
    """Value added, workers and investment for plants with 30+ employees."""
    if edition.startswith("202"):
        va, cap = (pd.read_csv(PROCESSED / f"ess_{edition}_table{t}.csv",
                               dtype={k: str for k in KEYS}) for t in ("3-03", "3-04"))
    else:
        va, cap = load_cells(int(edition), "3-03"), load_cells(int(edition), "3-04")
    keep = [c for c in ("machinery_investment", "capital_investment",
                        "capital_stock_year_end") if c in cap]
    d = va[KEYS + ["establishments", "employment", "value_added"]].merge(
        cap[KEYS + keep], on=KEYS)
    d["log_va"] = np.log((d.value_added / d.employment).where(lambda x: x > 0))
    for c in keep:
        d[f"log_{c}"] = np.log((d[c] / d.employment).where(lambda x: x > 0))
    d["log_size"] = np.log(d.employment / d.establishments)
    return d


def fit(formula: str, d: pd.DataFrame, x: str, weight: str = "employment") -> dict:
    m = smf.wls(formula, d, weights=d[weight]).fit(
        cov_type="cluster", cov_kwds={"groups": d.prefecture_code.astype(int)}, use_t=True)
    lo, hi = m.conf_int().loc[x]
    return {"estimate": m.params[x], "low": lo, "high": hi, "p": m.pvalues[x], "n": int(m.nobs)}


def question_1() -> dict:
    """Does investing more go with faster growth afterwards?"""
    fe = " + C(industry_code) + C(prefecture_code)"

    def run(start, end, x, control=True):
        a, b = plants_30plus(start), plants_30plus(end)
        d = a.merge(b[KEYS + ["log_va"]], on=KEYS, suffixes=("", "_end"))
        d["growth"] = d.log_va_end - d.log_va
        d = d.dropna(subset=["growth", x])
        return fit(f"growth ~ {x}" + (" + log_va" if control else "") + fe, d, x)

    return {
        "main: machinery 2021, growth 2021-2023":
            run("2021", "2023first", "log_machinery_investment"),
        "without the 2021 productivity control":
            run("2021", "2023first", "log_machinery_investment", control=False),
        "total investment instead of machinery":
            run("2021", "2023first", "log_capital_investment"),
        "old survey: total investment 2016, growth 2016-2018":
            run("2016", "2018", "log_capital_investment"),
    }


def older_share() -> pd.Series:
    age = pd.read_csv(PROCESSED / "census_manufacturing_age.csv", dtype={"prefecture_code": str})
    a = age[(age.census == 2020) & (age.prefecture_code != "00")].set_index("prefecture_code")
    return a[OLD].sum(axis=1) / a[AGE_BANDS].sum(axis=1)


def investment_cells() -> pd.DataFrame:
    d = pd.concat([plants_30plus(y).assign(year=y) for y in ("2021", "2022", "2023", "2024")])
    d["older"] = d.prefecture_code.map(older_share()) * 100
    return d.dropna(subset=["log_machinery_investment", "employment"])


def machinery_vs_industry() -> pd.Series:
    """Machinery investment per worker against the same industries nationally, 2021-2024.

    For the chart: average log gap to the industry's level that year, as a ratio.
    """
    d = investment_cells()
    w, y = d.employment, d.log_machinery_investment
    k = [d.industry_code, d.year]
    d["gap"] = y - (w * y).groupby(k).transform("sum") / w.groupby(k).transform("sum")
    g = (d.gap * w).groupby(d.prefecture_code).sum() / w.groupby(d.prefecture_code).sum()
    return np.exp(g) - 1


def question_2() -> dict:
    """Do prefectures with older workers invest more in machinery?"""
    d = investment_cells()
    f = "log_machinery_investment ~ older + C(industry_code):C(year)"
    return {"main": fit(f, d, "older"),
            "adding plant size": fit(f + " + log_size", d, "older")}


def question_3() -> tuple[dict, pd.DataFrame]:
    """Extra output per worker needed by 2030 to make up for fewer workers."""
    age = pd.read_csv(PROCESSED / "census_manufacturing_age.csv", dtype={"prefecture_code": str})
    # Scale to the totals adjusted for non-response, so 2015 and 2020 are comparable.
    scale = age.adjusted_total / age[AGE_BANDS].sum(axis=1)
    age[AGE_BANDS] = age[AGE_BANDS].mul(scale, axis=0)
    nat15 = age[(age.census == 2015)].iloc[0][AGE_BANDS].astype(float).values
    now = age[age.census == 2020].set_index("prefecture_code")[AGE_BANDS]
    nat20 = now.loc["00"].values

    # Share of each age group still there (or joined) five years later.
    move = np.append(nat20[1:-1] / nat15[:-2], nat20[-1] / nat15[-2:].sum())

    def step(w, young=1.0):
        out = np.empty_like(w)
        out[1:-1] = w[:-2] * move[:-1]
        out[-1] = w[-2:].sum() * move[-1]
        out[:3] = w[:3] * young  # under 30: held, or shrinking by a set rate
        return out

    names = (load_cells(2019).drop_duplicates("prefecture_code")
             .set_index("prefecture_code").prefecture_name.map(ROMAJI))
    rows = []
    for code, w in now.iterrows():
        w20 = w.values.astype(float)
        w30 = step(step(w20))
        fewer = step(step(w20, 0.95), 0.95)
        rows.append({"prefecture_code": code, "name": names.get(code, "Japan"),
                     "workers_2020": round(w20.sum()), "workers_2030": round(w30.sum()),
                     "older_share_2020": w[OLD].sum() / w20.sum(),
                     "rise_needed": w20.sum() / w30.sum() - 1,
                     "rise_needed_fewer_young": w20.sum() / fewer.sum() - 1})
    t = pd.DataFrame(rows)
    t["rise_needed_per_year"] = (1 + t.rise_needed) ** 0.1 - 1
    nat, p = t[t.prefecture_code == "00"].iloc[0], t[t.prefecture_code != "00"]
    p = p.sort_values("rise_needed", ascending=False)
    return {"national": nat.drop("prefecture_code").to_dict(),
            "highest": p.head(5)[["name", "rise_needed"]].values.tolist(),
            "lowest": p.tail(5)[["name", "rise_needed"]].values.tolist()}, t


def chart(t: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    apply_style()
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    named = {"Okinawa": (-6, 9), "Hokkaido": (6, 6), "Kagoshima": (6, 6), "Akita": (6, 6),
             "Kochi": (6, 6), "Aichi": (6, 8), "Shiga": (6, 6), "Yamaguchi": (6, 6),
             "Tokyo": (6, 6), "Osaka": (6, 6), "Kumamoto": (6, -13), "Saitama": (6, -12), "Yamanashi": (6, 6), "Mie": (6, 6)}
    ax.axhline(0, color=AXIS, lw=0.8)
    ax.scatter(t.older_share_2020 * 100, t.machinery_vs_industry * 100, s=36, color=BLUE,
               edgecolor=SURFACE, linewidth=0.8)
    for r in t.itertuples():
        if r.name in named:
            ax.annotate(r.name, (r.older_share_2020 * 100, r.machinery_vs_industry * 100),
                        xytext=named[r.name], textcoords="offset points", fontsize=8.5,
                        color=INK_SECONDARY)
    ax.set_title("Older factory workforces tend to go with less machinery investment")
    subtitle(ax, "Machinery investment per worker against the same industries nationally, 2021-2024")
    ax.set_xlabel("Manufacturing workers aged 55 or over, 2020 (%)")
    ax.set_ylabel("Above or below industry level (%)")
    source_note(fig, "Plants with 30+ employees. Economic Structure Survey and 2020 census, via e-Stat.")
    fig.savefig(PROJECT_ROOT / "outputs" / "charts" / "chart11_ageing_and_machinery.png")
    plt.close(fig)


def main() -> int:
    ensure_utf8_stdout()
    q1, q2 = question_1(), question_2()
    q3, table = question_3()
    out = {"question_1": q1, "question_2": q2, "question_3": q3}
    (PROJECT_ROOT / "metadata" / "automation_ageing.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    table["machinery_vs_industry"] = table.prefecture_code.map(machinery_vs_industry())
    table.to_csv(PROJECT_ROOT / "dashboard" / "data" / "ageing.csv", index=False,
                 encoding="utf-8-sig")
    chart(table[table.prefecture_code != "00"])
    for title, res in (("1. investment and later growth", q1), ("2. older workforces", q2)):
        print(title)
        for name, r in res.items():
            print(f"   {name}: {r['estimate']:+.4f} ({r['low']:+.4f} to {r['high']:+.4f}), "
                  f"p = {r['p']:.2g}, n = {r['n']}")
    print("3. rise in output per worker needed by 2030")
    print("  ", json.dumps(q3, ensure_ascii=False, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
