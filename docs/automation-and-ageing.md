# Automation and ageing

This is the question I started the project with: does automation raise productivity, and
can it make up for an ageing workforce?

There is still no public count of robots by prefecture. What the Economic Structure
Survey does publish, by prefecture and industry, is how much plants with 30 or more
employees spend on machinery each year. I use machinery investment per worker as the
measure of automation. It includes ordinary machines, so it is a proxy.

## Plan

I wrote this section before running anything on the new data. My first attempt at the
ageing question ran 15 tests on 47 prefectures and none survived a correction for
multiple comparisons, so this time there are two regressions, fixed in advance, plus one
calculation.

**1. Do places that invest more in machinery grow faster afterwards?**

- Unit: prefecture x industry, plants with 30+ employees
- Outcome: change in log value added per worker, 2021 to 2023 (first edition of the 2023
  figures, which is on the same basis as 2021)
- Main variable: log machinery investment per worker in 2021
- Controls: log value added per worker in 2021, industry and prefecture fixed effects
- Weighted by 2021 employment, standard errors clustered by prefecture
- Variations, all reported: without the 2021 productivity control; total investment
  instead of machinery; total investment in 2016 against growth 2016 to 2018 in the old
  survey

**2. Do prefectures with older workers invest more in machinery?**

- Unit: prefecture x industry x year, 2021 to 2024, plants with 30+ employees
- Outcome: log machinery investment per worker
- Main variable: share of the prefecture's manufacturing workers aged 55 or over, 2020 census
- Controls: industry x year fixed effects
- Weighted by employment, standard errors clustered by prefecture
- Variation, reported: adding log workers per plant

**3. How much would output per worker have to rise to make up for retirements by 2030?**

A calculation, not a test. Take each prefecture's manufacturing workers by age in the
2020 census and age them forward ten years using the national rates at which each age
group grew or shrank between 2015 and 2020. The number of workers aged 15-19 is held at
its 2020 level. The rise needed is workers in 2020 divided by workers in 2030, minus one.
