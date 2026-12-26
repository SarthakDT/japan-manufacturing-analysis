# Manufacturing productivity in Japan's 47 prefectures

[![checks](https://github.com/SarthakDT/japan-manufacturing-analysis/actions/workflows/checks.yml/badge.svg)](https://github.com/SarthakDT/japan-manufacturing-analysis/actions/workflows/checks.yml)

I started this to see what patterns I could find in the manufacturing data on Japan's e-Stat API. I wanted to measure productivity as value added (VA) per worker over several years, and check whether automation raises it. The bigger question was whether data could say anything useful about the ageing workforce in Japanese manufacturing.

There is no public robot data by prefecture, so I use what plants spend on machinery per worker. My first try at the ageing question was 15 separate tests on 2016-2019 data, and none survived a multiple-comparison correction. For the second try I used newer data (2021-2024) and [wrote the method down before running it](docs/automation-and-ageing.md).

## What I found

**Automation and ageing**

- Prefectures with older factory workers tend to invest less in machinery: about 5.5% less per worker for each extra percentage point of workers aged 55 or over, comparing plants in the same industry. More than half of that is because their plants are smaller.
- Japan needs about 9% more output per worker by 2030 to make up for fewer factory workers. For Aichi it is 2%, for Hokkaido, Kochi and Okinawa 17%.
- Whether machinery investment raises productivity two years later is not clear from this data. The estimate is positive but the range includes zero.

So the places that would need automation most are often the ones investing least in it.

![Ageing and machinery investment](outputs/charts/chart11_ageing_and_machinery.png)

**Why prefectures differ** (VA per worker, nominal, 2024)

- Yamaguchi (25.2 million yen) and Tokushima (24.3) lead. Aichi, the biggest manufacturing region, is 4th.
- Which industries a prefecture has is usually not the main reason it is ahead or behind. How it does within its industries matters more in 36-39 of 47 prefectures, every year and in both surveys.
- Specialising matters a lot for the leaders. In 2019 Tokushima's industries were slightly below national rates, and its whole lead came from concentrating in what it does best.
- Kumamoto went from 22nd in 2021 to 21st in 2024. If TSMC's fab changes that, it is not visible yet.

None of this is causal.

## Problems in the data

- Two surveys, not one series. 2016-2019 is the Census of Manufacture. 2021-2024 is the Economic Structure Survey, which also counts plants with 1-3 workers. I never compare levels across the two.
- The old survey's year labels are misleading. From 2017 the money columns are for the previous year, so the file labelled 2019 has 2018 value added. I confirmed it by matching national totals between surveys ([details](docs/reference-years.md)).
- Small cells are suppressed for confidentiality. I keep them as missing, not zero.
- The new files list big cities next to prefectures, so adding everything up counts them twice.
- Investment and capital data only cover plants with 30 or more employees.

## Running it

The processed data is in the repo, so no API key is needed:

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py    # dashboard
python src/run_checks.py              # all checks, about a minute
```

`python src/ess.py --download` fetches the 2021-2024 files again, no key needed. For the older years, get a free [e-Stat key](https://www.e-stat.go.jp/mypage/user/preregister), set `ESTAT_APP_ID`, and start with `src/fetch_estat.py`.

## Where things are

- `src/`: download, validation, analysis
- `sql/`: DuckDB tables and views
- `app/`: Streamlit dashboard
- `dashboard/`: data and notes for a Tableau version
- `notebooks/`: exploration, industry mix, clustering, outliers (2016-2019)
- `docs/`: variable definitions and data notes

## Source

METI Census of Manufacture, Economic Census and Economic Structure Survey, and the 2015 and 2020 population censuses, through e-Stat. MIT licence.

> この分析は、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。
