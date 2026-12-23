Almost 28 million people live in Australia, nearly 400,000 more than a year earlier (June 2026). This dataset gives the official count for every state and territory, by sex, at the end of each year since 1788, and births, deaths and migration by quarter since 1981.

**The early counts are not everyone living in Australia.** They began with the British colony, and they leave out Aboriginal and Torres Strait Islander people until 1961. The first count, for 1788, is 859 people. The smallest estimate of the Aboriginal and Torres Strait Islander population at that time is about 315,000, and the [Australian Bureau of Statistics (ABS)](https://www.abs.gov.au/methodologies/historical-population-methodology/2021) says other estimates are over a million.

Updated quarterly, after the ABS publishes new estimates. The latest figures are for 30 June 2026.

## What stands out

- **2023 had the biggest rise on record, about 640,000 people.** That is growth of 2.4%. It has since slowed to 1.4% a year. In 2020, the first year of the pandemic, it was 0.4%.
- **Most of the growth is now from migration.** In the year to June 2026, 290,000 more people moved to Australia than left, and there were 100,000 more births than deaths.
- **Victoria had the most people in the official count from 1854 to 1891.** New South Wales has led ever since, and now has 31% of the population to Victoria's 26%. Victoria's count grew more than fivefold from 1851 to 1860, during the gold rush.
- **Western Australia is growing fastest,** by 2.1% in the year to June 2026. Tasmania grew by 0.5%.
- **In 1828 the colonies had more than three men for each woman.** Women have outnumbered men in Australia every year since 1978.

## Data

- `data/population-by-state.csv`: population at 31 December by year, state and sex. It marks who is left out and which method was used.
- `data/australia-by-year.csv`: Australia only, one row a year.
- `data/quarterly-change.csv`: population, births, deaths and migration by state and quarter, since 1981.
- `data/aboriginal-and-torres-strait-islander-minimum-estimates.csv`: the smallest estimates by state for 14 years from 1788 to 1971, by L.R. Smith.

## Caveats

- **Who was left out:** until 1967 the Constitution required "Aboriginal natives" to be left out of population figures, and officials didn't apply that to everyone of Aboriginal descent. The ABS includes estimates from 1961. In the Northern Territory the count nearly doubled that year, from 25,000 to 45,000.
- **The gap can change the ranking.** With Smith's smallest estimates added, New South Wales was already slightly ahead of Victoria in 1891.
- **The method changed in 1971.** Earlier figures count the people present in Australia. Later ones count the people who usually live there. Don't read the jump in 1971 as growth.
- **Borders changed.** New South Wales includes Victoria until 1851 and Queensland until 1859. South Australia includes the Northern Territory, and New South Wales the Australian Capital Territory, until 1911.
- **States don't quite add up to Australia from 1993,** when the total began to include places such as Christmas Island. The gap is under 5,000 people.
- **Births, deaths and migration don't fully explain the change in population before mid-2021,** because the ABS corrects its estimates after each census. Recent figures will be revised too.
- **The way migrants are counted changed in 2006.** Don't compare migration before and after.

## Source and licence

Source: Australian Bureau of Statistics, [Historical Population, 2021](https://www.abs.gov.au/statistics/people/population/historical-population/2021) (up to 1980, and Smith's estimates) and [National, state and territory population](https://www.abs.gov.au/statistics/people/population/national-state-and-territory-population/latest-release) (from 1981), retrieved 23 December 2026. The two agree exactly for 1981 to 2020. Smith's estimates are from L.R. Smith, The Aboriginal Population of Australia (Australian National University Press, 1980).

Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [ABS says](https://www.abs.gov.au/website-privacy-copyright-and-disclaimer): "All material presented on this website is provided under a Creative Commons Attribution 4.0 International licence", with exceptions such as logos and content supplied by third parties.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/australia-population/blob/main/.github/workflows/update.yml) downloads the ABS estimates on the 30th of March, June, September and December. The build stops if a table's layout changes or states go missing. By hand: `scripts/fetch.py`, then `scripts/build.py` (Python 3).
