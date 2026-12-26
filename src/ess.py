"""
Economic Structure Survey (2021 onward) and census age tables.

The Census of Manufacture ended with reference year 2019. Its replacement for
factories is the manufacturing part of the Economic Structure Survey. This script
downloads the regional workbooks from e-Stat (no API key needed), checks them and
writes them in the same layout as the older files, so dataset.load_cells() works
for both.

    python src/ess.py --download    # fetch the workbooks (about 45 MB)
    python src/ess.py               # rebuild processed_data/ from them
    python src/ess.py --check       # check the committed files only

The two surveys are not directly comparable. The new one covers all incorporated
plants, including those with 1-3 workers; the old one covered plants with 4 or more.
"""

import argparse
import hashlib
import json
import sys
import urllib.request

import numpy as np
import pandas as pd

from dataset import PROCESSED, PROJECT_ROOT, ensure_utf8_stdout, load_cells

RAW = PROJECT_ROOT / "raw_data" / "economic_structure_survey"
URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind={}"

# reference year -> e-Stat file. 2023 was published twice: the first edition is on the
# same basis as 2021-2022, the second was recalculated to match 2024.
SURVEYS = {
    "2021": "000040137360",
    "2022": "000040194121",
    "2023first": "000040312314",
    "2023": "000040480518",
    "2024": "000040480531",
}
CENSUS = {
    "age_2020": ("000032201184", 0),       # workers by age and industry, prefectures
    "age_2015": ("000031569361", 1),       # the same, national, csv
    "adjusted_2020": ("000032201522", 0),  # totals adjusted for non-response
    "adjusted_2015": ("000032201533", 0),
}

BASE = ["year", "industry_code", "industry_name", "prefecture_code", "prefecture_name"]
# sheet, first data row, {column position: name}
SHEETS = {
    "3-01": ("第１表", {7: "establishments", 8: "employment", 11: "shipments", 12: "value_added"}),
    "3-03": ("第３表", {7: "establishments", 11: "employment", 14: "shipments", 16: "value_added"}),
    "3-04": ("第４表", {7: "establishments", 16: "machinery_investment",
                       20: "capital_investment", 26: "capital_stock_year_end"}),
}
# A few header words per column, so a changed layout fails instead of loading wrong numbers.
HEADERS = {
    "3-01": {8: "従業者数", 11: "製造品出荷額等", 12: "付加価値額"},
    "3-03": {11: "従業者数", 14: "製造品出荷額等", 16: "付加価値額"},
    "3-04": {16: "機械及び装置", 20: "投資総額", 26: "年末現在高"},
}
AGE_BANDS = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
             "55-59", "60-64", "65-69", "70-74", "75-79", "80-84", "85+"]


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    files = {k: (i, 0) for k, i in SURVEYS.items()} | CENSUS
    manifest = {}
    for name, (file_id, kind) in files.items():
        url = URL.format(file_id, kind)
        data = urllib.request.urlopen(url, timeout=300).read()
        path = RAW / f"{name}.{'csv' if kind else 'xlsx'}"
        path.write_bytes(data)
        manifest[name] = {"url": url, "bytes": len(data),
                          "sha256": hashlib.sha256(data).hexdigest()}
        print(f"  {name}: {len(data):,} bytes")
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


def _split(raw: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Value and flag. X is withheld, *** means there is nothing to report."""
    s = raw.astype(str).str.strip()
    flag = pd.Series("ok", index=raw.index)
    flag[s.isin(["X", "x", "Ｘ"])] = "suppressed"
    flag[s.isin(["***", "-", "None", "nan", ""])] = "nil_or_na"
    value = pd.to_numeric(s.where(flag == "ok").str.replace(",", ""), errors="raise")
    return value, flag


def read_table(path, table: str) -> pd.DataFrame:
    sheet, columns = SHEETS[table]
    raw = pd.read_excel(path, sheet_name=sheet, header=None, dtype=str)
    start = raw.index[raw[2].astype(str).str.fullmatch(r"20\d\d")][0]
    head = raw.iloc[:start].fillna("").agg("".join)
    for pos, word in HEADERS[table].items():
        if word not in head[pos]:
            raise SystemExit(f"{path.name} {sheet}: column {pos} is not {word}")
    d = raw.iloc[start:]
    d = d[d[2].astype(str).str.fullmatch(r"20\d\d")]
    out = d[[2, 3, 4, 5, 6]].copy()
    out.columns = BASE
    out["year"] = out.year.astype(int)
    for pos, name in columns.items():
        out[name], out[f"{name}_flag"] = _split(d[pos])
    # 01-47 are prefectures. 61-81 are the big cities, already counted in them.
    # The totals block also repeats earlier years, so keep only this workbook's year.
    keep = out.prefecture_code.astype(int).le(47) & out.year.eq(int(path.stem[:4]))
    return out[keep].reset_index(drop=True)


def build() -> None:
    totals = []
    names = (load_cells(2019).drop_duplicates("prefecture_code")
             .set_index("prefecture_code").prefecture_name)
    for label in SURVEYS:
        for table in SHEETS:
            t = read_table(RAW / f"{label}.xlsx", table)
            if table == "3-01":
                # Published totals, prefectures and national
                tot = t[t.industry_code == "00"].copy()
                tot["edition"] = label
                totals.append(tot)
            t = t[(t.industry_code != "00") & (t.prefecture_code != "00")].copy()
            grid = pd.MultiIndex.from_product(
                [names.index, sorted(t.industry_code.unique())],
                names=["prefecture_code", "industry_code"])
            industry = t.drop_duplicates("industry_code").set_index("industry_code").industry_name
            t = t.set_index(["prefecture_code", "industry_code"]).reindex(grid).reset_index()
            t["year"] = int(label[:4])
            t["prefecture_name"] = t.prefecture_code.map(names)
            t["industry_name"] = t.industry_code.map(industry)
            for c in SHEETS[table][1].values():
                t[f"{c}_flag"] = t[f"{c}_flag"].fillna("absent_from_source")
            lead = ["year", "prefecture_code", "prefecture_name", "industry_code", "industry_name"]
            t = t[lead + [c for c in t.columns if c not in lead]]
            t.to_csv(PROCESSED / f"ess_{label}_table{table}.csv", index=False,
                     encoding="utf-8-sig")
    tot = pd.concat(totals)[["edition", "year", "prefecture_code", "establishments",
                             "employment", "shipments", "value_added"]]
    tot.to_csv(PROCESSED / "ess_prefecture_totals.csv", index=False, encoding="utf-8-sig")
    build_census()


def _adjusted_total(path) -> pd.Series:
    """Manufacturing workers by area, adjusted for non-response."""
    raw = pd.read_excel(path, header=None, dtype=str)
    d = raw[(raw[2] == "0_総数") & (raw[4] == "E_製造業") & raw[1].astype(str).str.match(r"\d\d000_")]
    return pd.Series(d[5].astype(float).values, index=d[1].str[:2].values)


def build_census() -> None:
    raw = pd.read_excel(RAW / "age_2020.xlsx", header=None, dtype=str)
    d = raw[(raw[3] == "0_総数") & (raw[5] == "E_製造業")
            & raw[2].astype(str).str.match(r"\d\d000_")]
    rows = d[list(range(7, 22))].replace("-", "0").astype(float)
    rows.columns = AGE_BANDS
    rows.insert(0, "prefecture_code", d[2].str[:2])
    rows.insert(0, "census", 2020)

    old = pd.read_csv(RAW / "age_2015.csv", header=None, dtype=str, encoding="cp932",
                      skiprows=10)
    old = old[(old[4] == "danjo.0000") | (old[3] == "danjo.0000")]
    age_col = 5 if old[5].astype(str).str.startswith("nen5G").any() else 6
    old = old[old[age_col].astype(str).str.match(r"nen5G\.00(0[1-9]|1[0-5])")]
    header = pd.read_csv(RAW / "age_2015.csv", header=None, dtype=str, encoding="cp932",
                         skiprows=9, nrows=1).iloc[0]
    col = header.index[header.astype(str).str.contains("製造業")][0]
    first = dict(zip(AGE_BANDS, old[col].astype(float)))
    out = pd.concat([pd.DataFrame([{"census": 2015, "prefecture_code": "00", **first}]), rows])
    for y in (2015, 2020):
        adj = _adjusted_total(RAW / f"adjusted_{y}.xlsx")
        m = out.census == y
        out.loc[m, "adjusted_total"] = out[m].prefecture_code.map(adj)
    out.to_csv(PROCESSED / "census_manufacturing_age.csv", index=False)


def check() -> int:
    bad = 0

    def report(label, ok):
        nonlocal bad
        bad += not ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")

    tot = pd.read_csv(PROCESSED / "ess_prefecture_totals.csv", dtype={"prefecture_code": str})
    for label, g in tot.groupby("edition"):
        nat = g[g.prefecture_code == "00"].iloc[0]
        pref = g[g.prefecture_code != "00"]
        report(f"{label}: 47 prefectures add up to the published employment total",
               len(pref) == 47 and pref.employment.sum() == nat.employment)
        gap = abs(pref.value_added.sum() - nat.value_added)
        report(f"{label}: and to value added, within rounding ({gap:.0f} million yen)", gap <= 47)
        cells = pd.read_csv(PROCESSED / f"ess_{label}_table3-01.csv",
                            dtype={"prefecture_code": str})
        report(f"{label}: 47 x 24 cells", len(cells) == 47 * 24)
        by_pref = cells.groupby("prefecture_code").employment.sum()
        want = pref.set_index("prefecture_code").employment
        report(f"{label}: industries add up to each prefecture's employment "
               f"(worst gap {(by_pref - want).abs().max():.0f})",
               (by_pref - want).abs().max() == 0)
        va = cells.groupby("prefecture_code").value_added.sum()
        hidden = 1 - va.sum() / pref.value_added.sum()
        report(f"{label}: suppressed value added is {hidden:.2%} of the total", 0 <= hidden < 0.02)
    age = pd.read_csv(PROCESSED / "census_manufacturing_age.csv", dtype={"prefecture_code": str})
    new = age[age.census == 2020].set_index("prefecture_code")[AGE_BANDS]
    report("census: prefectures add up to the national figure in every age band",
           np.allclose(new.drop("00").sum(), new.loc["00"]))
    report("census: 47 prefectures plus national, each with an adjusted total",
           len(new) == 48 and age.adjusted_total.notna().all())
    print("ess checks:", "ALL PASSED" if not bad else f"{bad} FAILED")
    return bad


if __name__ == "__main__":
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.download:
        download()
    if not a.check:
        build()
    sys.exit(1 if check() else 0)
