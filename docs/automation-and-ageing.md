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

## What changed from the plan

Only part 3. Holding just the 15-19 group fixed gave nonsense: Tokyo needed +27% and
Yamaguchi -6%. In Tokyo very few people start factory work before 20, and multiplying that
small group by the national rate carried the error forward for ten years. I now hold
everyone under 30 at the 2020 level and only age forward the older groups. Parts 1 and 2
ran as planned.

## Results

**1. Investment and later growth: not clear.** Doubling machinery investment per worker in
2021 went with about 2% more growth in value added per worker by 2023, but the range
includes zero.

| Version | Estimate | 95% interval | p |
|---|---|---|---|
| Main | +0.029 | -0.009 to +0.067 | 0.13 |
| Without the 2021 productivity control | -0.000 | -0.031 to +0.030 | 0.98 |
| Total investment instead of machinery | +0.033 | -0.010 to +0.076 | 0.13 |
| Old survey, 2016 investment, growth to 2018 | +0.069 | +0.024 to +0.113 | 0.004 |

The old survey does show a link, but it is one version out of four and not the main one, so
I don't count this as evidence that automation raised productivity. Two years may also be
too short for new machines to pay off.

**2. Older workforces: less investment.** For each extra percentage point of workers aged
55 or over, plants invest about 5.5% less in machinery per worker than plants in the same
industry elsewhere (-0.057, 95% interval -0.082 to -0.031, p < 0.001). It shows up in each
of the four years and does not depend on any one prefecture.

Adding plant size cuts it by more than half (-0.025, -0.050 to +0.000, p = 0.05). So a good
part of the story is that prefectures with older workers have smaller plants. There are
exceptions: Hokkaido has one of the oldest workforces and invests slightly above its
industry level.

![Ageing and machinery investment](../outputs/charts/chart11_ageing_and_machinery.png)

**3. What ageing asks for: about 9% more output per worker by 2030**, or 0.8% a year, just
to stand still. It ranges from 2% in Aichi to 17% in Okinawa, Kochi and Hokkaido. If the
number of workers under 30 also falls by 5% every five years, the national figure is 11%.

## Limits

- Everything here is an association. Older regions may invest less because of size,
  profits, or what they make, not because of age.
- Machinery investment covers plants with 30 or more employees only. Smaller plants are
  probably where ageing is worst.
- The census counts workers where they live, the survey counts them where they work. That
  matters most around Tokyo and Osaka.
- Value added is nominal, so part of the growth after 2021 is inflation. The needed rise in
  part 3 is in real terms, and the two should not be compared directly.
