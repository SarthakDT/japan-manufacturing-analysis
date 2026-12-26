# Manufacturing productivity in Japan's 47 prefectures

[![checks](https://github.com/SarthakDT/japan-manufacturing-analysis/actions/workflows/checks.yml/badge.svg)](https://github.com/SarthakDT/japan-manufacturing-analysis/actions/workflows/checks.yml)

I started this to see what patterns I could find in the manufacturing data on Japan's e-Stat API. I wanted to measure productivity as value added (VA) per worker over several years, and check whether automation raises it. The bigger question was whether data could say anything useful about the ageing workforce in Japanese manufacturing.

Only part of that worked out. There is no public robot data by prefecture, so I used capital per worker as a stand-in. With 47 prefectures and four years of data, none of my tests on ageing survived a multiple-comparison correction, so I don't report them as findings. What the data can answer is where the gaps between prefectures come from, and that is what this repo is about now.

## What I found

VA per worker, nominal, 2019 unless stated:

- Aichi makes 12.8% of Japan's manufacturing value added but is only 7th per worker. Yamaguchi is 1st (20.3 million yen), mostly because of chemicals.
- Industries differ a lot more than prefectures: petroleum and coal is at 34.8 million yen per worker, leather at 5.9.
- Even so, the mix of industries is usually not the main reason a prefecture is ahead or behind. In 36-37 of 47 prefectures, how it does within its industries matters more.
- 26 prefectures are behind on both, including Osaka, Saitama and Tokyo.
- Industries with more capital per worker have higher VA per worker (Spearman +0.72). I found no such link for growth across prefectures.

![Shift-share decomposition](outputs/charts/chart6_shift_share_decomposition.png)

None of this is causal. "Within industry" also includes product mix, plant size and equipment age, so it is not a pure efficiency measure.

## Problems in the data

- The year labels are misleading. From the 2017 survey onwards the money columns are for the previous year, so the file labelled 2019 has 2018 value added. I confirmed it by matching national totals between surveys ([details](docs/reference-years.md)).
- Small cells are suppressed for confidentiality. I keep them as missing, not zero, and take prefecture totals from the published total row.
- The series stops at 2020. The survey that replaced it has no prefecture breakdown for manufacturing.
- Capital data only covers plants with 30 or more employees; everything else covers 4 or more.

## Running it

The processed data is in the repo, so no API key is needed:

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py    # dashboard
python src/run_checks.py              # all checks, about a minute
```

To download the raw data again, get a free [e-Stat key](https://www.e-stat.go.jp/mypage/user/preregister), set `ESTAT_APP_ID`, and start with `src/fetch_estat.py`.

## Where things are

- `src/`: download, validation, analysis
- `sql/`: DuckDB tables and views
- `app/`: Streamlit dashboard
- `dashboard/`: data and notes for a Tableau version
- `notebooks/`: exploration, industry mix, clustering, outliers
- `docs/`: variable definitions and data notes

## Source

METI Census of Manufacture and the 2021 Economic Census, through the e-Stat API. MIT licence.

> この分析は、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。
