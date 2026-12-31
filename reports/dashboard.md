# Weather Warehouse - daily dashboard

Generated 2026-12-31 20:06 UTC.

Model output, not station readings. Rows marked in progress include forecast hours, so their averages, extremes and totals can still change. Ended days can still have missing hours: `hourly_values` counts the hourly rows held, not observations.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hourly_values | day_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-31 | 0.81 | -1.8 | 5.4 | 0.0 | 17.0 | 24 | in progress (includes forecast hours) |
| New York | 2026-12-31 | 2.03 | -0.9 | 7.7 | 0.0 | 13.8 | 24 | in progress (includes forecast hours) |
| Newark | 2026-12-31 | 2.44 | -0.7 | 8.8 | 0.0 | 13.0 | 24 | in progress (includes forecast hours) |
| San Francisco | 2026-12-31 | 10.68 | 9.0 | 12.9 | 10.4 | 12.1 | 24 | in progress (includes forecast hours) |
| Chicago | 2026-12-30 | 0.37 | -1.6 | 3.9 | 0.0 | 10.6 | 24 | ended |
| New York | 2026-12-30 | 2.99 | 0.1 | 7.0 | 4.0 | 23.9 | 24 | ended |
| Newark | 2026-12-30 | 3.16 | 0.2 | 7.1 | 4.3 | 22.5 | 24 | ended |
| San Francisco | 2026-12-30 | 11.93 | 9.3 | 13.7 | 0.4 | 28.6 | 24 | ended |
| Chicago | 2026-12-29 | 1.52 | -0.5 | 4.9 | 0.0 | 15.8 | 24 | ended |
| New York | 2026-12-29 | 5.02 | 3.7 | 6.8 | 0.4 | 23.5 | 24 | ended |
| Newark | 2026-12-29 | 5.3 | 3.6 | 7.2 | 0.8 | 24.6 | 24 | ended |
| San Francisco | 2026-12-29 | 10.76 | 9.5 | 12.5 | 25.5 | 33.8 | 24 | ended |
| Chicago | 2026-12-28 | 1.43 | -0.6 | 4.1 | 0.0 | 19.1 | 24 | ended |
| New York | 2026-12-28 | 6.26 | 4.4 | 7.4 | 35.2 | 36.2 | 24 | ended |
| Newark | 2026-12-28 | 5.97 | 4.8 | 6.9 | 38.6 | 36.5 | 24 | ended |
| San Francisco | 2026-12-28 | 11.16 | 10.0 | 12.8 | 20.2 | 16.8 | 24 | ended |
| Chicago | 2026-12-27 | 2.89 | -0.2 | 6.1 | 1.1 | 14.3 | 24 | ended |
| New York | 2026-12-27 | 4.6 | 0.8 | 8.3 | 0.0 | 17.3 | 24 | ended |
| Newark | 2026-12-27 | 4.23 | 0.5 | 8.0 | 0.0 | 16.7 | 24 | ended |
| San Francisco | 2026-12-27 | 10.04 | 7.4 | 12.2 | 0.0 | 11.6 | 24 | ended |
| Chicago | 2026-12-26 | 2.76 | 0.8 | 5.6 | 0.0 | 20.7 | 24 | ended |
| New York | 2026-12-26 | 3.21 | -0.4 | 7.4 | 0.0 | 20.1 | 24 | ended |
| Newark | 2026-12-26 | 3.29 | -0.4 | 8.3 | 0.0 | 16.5 | 24 | ended |
| San Francisco | 2026-12-26 | 11.95 | 8.8 | 14.2 | 37.2 | 22.5 | 24 | ended |
| Chicago | 2026-12-25 | -3.35 | -7.2 | 0.9 | 0.0 | 28.7 | 24 | ended |
| New York | 2026-12-25 | 4.23 | 0.4 | 13.9 | 4.4 | 31.4 | 24 | ended |
| Newark | 2026-12-25 | 4.2 | 0.5 | 13.2 | 4.1 | 26.7 | 24 | ended |
| San Francisco | 2026-12-25 | 10.74 | 8.5 | 13.3 | 3.6 | 14.5 | 24 | ended |
| Chicago | 2026-12-24 | -5.32 | -7.2 | -3.2 | 0.0 | 37.0 | 24 | ended |
| New York | 2026-12-24 | 15.94 | 14.9 | 16.9 | 79.2 | 41.6 | 24 | ended |

## Heat / cold exposure (completed days)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold, for ended city-local days only, so later forecast hours are not counted. An ended day may have missing hours. Model output; illustrative thresholds, not clinical guidance.

| city | days | first day | last day | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 8 | 2026-12-23 | 2026-12-30 | 0 | 72 | 0.0 | 231.7 |
| New York | 8 | 2026-12-23 | 2026-12-30 | 0 | 5 | 0.0 | 0.7 |
| Newark | 8 | 2026-12-23 | 2026-12-30 | 0 | 7 | 0.0 | 1.4 |
| San Francisco | 8 | 2026-12-23 | 2026-12-30 | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| San Francisco | 2026-11-11 | 16.03 | 2.48 |
| Chicago | 2026-12-24 | -5.32 | -2.36 |
| San Francisco | 2026-11-12 | 15.78 | 2.34 |
| San Francisco | 2026-11-10 | 15.73 | 2.31 |
| Newark | 2026-12-15 | 16.37 | 2.26 |
| Newark | 2026-12-24 | 16.36 | 2.26 |
| Chicago | 2026-11-21 | 12.69 | 2.18 |
| New York | 2026-12-24 | 15.94 | 2.07 |

## Precipitation

Model output in mm for ended city-local days. The chart also shows the day in progress, which includes forecast hours and is not in this table. Check the day counts before comparing cities.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) | days counted | first day | last day |
| --- | ---: | ---: | ---: | --- | --- |
| Newark | 262.1 | 14 | 52 | 2026-11-09 | 2026-12-30 |
| New York | 259.8 | 13 | 52 | 2026-11-09 | 2026-12-30 |
| San Francisco | 259.5 | 21 | 52 | 2026-11-09 | 2026-12-30 |
| Chicago | 86.0 | 13 | 52 | 2026-11-09 | 2026-12-30 |

## City leaders, 2026-12-30 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (13.7 C)
- Coldest low: Chicago (-1.6 C)
- Wettest: Newark (4.3 mm)
- Windiest: San Francisco (28.6 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). Rows returned by the last successful fetch include any overlapping hours. The latest hour held is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Rows returned | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | ---: | --- |
| Chicago | 2026-12-31 15:06:32.698256 | 0.0 | 192 | 0 | 2026-12-31 23:00:00 |
| New York | 2026-12-31 15:06:32.698256 | 0.0 | 192 | 0 | 2026-12-31 23:00:00 |
| Newark | 2026-12-31 15:06:32.698256 | 0.0 | 192 | 0 | 2026-12-31 23:00:00 |
| San Francisco | 2026-12-31 15:06:32.698256 | 0.0 | 192 | 0 | 2026-12-31 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Streak at latest stored ended date (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 3 | 8 |
| New York | 0 | 12 |
| Newark | 0 | 12 |
| San Francisco | 1 | 16 |

## Freeze-thaw days

Completed days with a low at or below 0 C and a high above it. Model output; a plain temperature screen that could prompt a look at property or road exposure, not a measure of damage. The last column counts those days with at least 1 mm of precipitation; it does not show whether the wet and the freezing hours overlapped.

| City | Freeze-thaw days | Days checked | Days skipped (missing low or high) | Latest | With 1 mm+ precipitation |
| --- | ---: | ---: | ---: | --- | ---: |
| Chicago | 27 | 52 | 0 | 2026-12-30 | 4 |
| Newark | 7 | 52 | 0 | 2026-12-26 | 0 |
| New York | 5 | 52 | 0 | 2026-12-26 | 0 |
| San Francisco | 0 | 52 | 0 | - | 0 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-24 | -5.32 | 52 |
| New York | 2026-12-24 | 15.94 | 2026-12-19 | 1.98 | 52 |
| Newark | 2026-12-15 | 16.37 | 2026-12-20 | 1.97 | 52 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-23 | 7.28 | 52 |

## Week over week temperature

Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. Cities with a missing date or temperature in those windows are omitted. Ended dates do not guarantee full hourly coverage. The minimum is the fewest stored hourly rows on any one date in either window. Two short windows of model output, not a climate trend.

| City | Latest local dates | Mean (C) | Previous local dates | Mean (C) | Change (C) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-24 to 2026-12-30 | 0.04 | 2026-12-17 to 2026-12-23 | 3.07 | -3.02 | 24 |
| New York | 2026-12-24 to 2026-12-30 | 6.04 | 2026-12-17 to 2026-12-23 | 4.72 | +1.31 | 24 |
| Newark | 2026-12-24 to 2026-12-30 | 6.07 | 2026-12-17 to 2026-12-23 | 4.75 | +1.33 | 24 |
| San Francisco | 2026-12-24 to 2026-12-30 | 10.81 | 2026-12-17 to 2026-12-23 | 9.13 | +1.68 | 24 |

## Week over week heating degree days (base 18 C)

Same two 7-day windows of ended local dates. A higher total means colder days relative to the illustrative base, a rough proxy for heating need. It is not an energy use or cost figure.

| City | Latest window | Previous window | Change | Min. hours on any date |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 125.7 | 104.5 | +21.2 | 24 |
| New York | 83.8 | 92.9 | -9.1 | 24 |
| Newark | 83.5 | 92.8 | -9.3 | 24 |
| San Francisco | 50.4 | 62.1 | -11.7 | 24 |

## Month summary, latest two months

Completed days only, model output. A month marked partial has fewer day rows than calendar days, so do not compare its rain total with a full month. Each measure uses the days that have a value.

| City | Month | Days | Mean temp (C) | Rain (mm) | Peak wind (km/h) |
| --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11 (partial) | 22/30 | 5.83 | 43.1 | 36.7 |
| Chicago | 2026-12 (partial) | 30/31 | 2.68 | 42.9 | 37 |
| New York | 2026-11 (partial) | 22/30 | 9.68 | 78.1 | 42 |
| New York | 2026-12 (partial) | 30/31 | 7.24 | 181.7 | 41.6 |
| Newark | 2026-11 (partial) | 22/30 | 9.52 | 89.3 | 40 |
| Newark | 2026-12 (partial) | 30/31 | 7.05 | 172.8 | 39.2 |
| San Francisco | 2026-11 (partial) | 22/30 | 12.62 | 126.5 | 29.3 |
| San Francisco | 2026-12 (partial) | 30/31 | 9.97 | 133 | 33.8 |

## Week over week precipitation

Totals for the latest 7 ended local dates vs the 7 before. Model output; rain is uneven, so two weeks are not a trend. The minimum is the fewest hourly rows on any date in either window.

| City | Latest local dates | Total (mm) | Previous local dates | Total (mm) | Change (mm) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-24 to 2026-12-30 | 1.1 | 2026-12-17 to 2026-12-23 | 14.5 | -13.4 | 24 |
| New York | 2026-12-24 to 2026-12-30 | 123.2 | 2026-12-17 to 2026-12-23 | 0.0 | +123.2 | 24 |
| Newark | 2026-12-24 to 2026-12-30 | 114.8 | 2026-12-17 to 2026-12-23 | 0.8 | +114.0 | 24 |
| San Francisco | 2026-12-24 to 2026-12-30 | 94.4 | 2026-12-17 to 2026-12-23 | 18.8 | +75.6 | 24 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Days with under 24 hourly values | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 52 | 0 | 727.4 | 0.0 |
| New York | 52 | 0 | 505.9 | 0.0 |
| Newark | 52 | 0 | 515.0 | 0.0 |
| San Francisco | 52 | 0 | 359.1 | 0.0 |

## Wettest completed days

Model output, current window only.

| City | Day | Precip (mm) |
| --- | --- | ---: |
| New York | 2026-12-24 | 79.2 |
| Newark | 2026-12-24 | 67.0 |
| San Francisco | 2026-11-18 | 46.4 |
| Newark | 2026-11-26 | 43.5 |
| New York | 2026-11-26 | 40.8 |

## Windiest completed days

Maximum hourly wind speed. Model output, current window only.

| City | Day | Max wind (km/h) |
| --- | --- | ---: |
| New York | 2026-11-26 | 42.0 |
| New York | 2026-12-24 | 41.6 |
| New York | 2026-12-14 | 40.8 |
| Newark | 2026-11-26 | 40.0 |
| New York | 2026-12-07 | 39.3 |

## Day-to-day temperature volatility

Mean absolute change in daily average temperature between consecutive completed days. Model output, current window only.

| City | Day pairs | Mean change (C) | Largest swing (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 51 | 2.34 | 13.82 | 2026-12-24 |
| New York | 51 | 2.93 | 11.71 | 2026-12-25 |
| Newark | 51 | 2.96 | 12.16 | 2026-12-25 |
| San Francisco | 51 | 0.85 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 52 | 28 | 53.8% | -7.6 | 2026-12-16 |
| New York | 52 | 5 | 9.6% | -1.5 | 2026-12-20 |
| Newark | 52 | 7 | 13.5% | -4.1 | 2026-12-20 |
| San Francisco | 52 | 0 | 0.0% | 3.8 | 2026-12-23 |

## Longest spell at or below 0 C

Consecutive hourly values on ended local dates; a missing hour ends a spell. Local times, start and end hours inclusive. Model output; an illustrative cold-exposure view, not an advisory.

| City | Hours | First hour | Last hour |
| --- | ---: | --- | --- |
| Chicago | 47 | 2026-12-23 22:00 | 2026-12-25 20:00 |
| New York | 5 | 2026-12-26 03:00 | 2026-12-26 07:00 |
| Newark | 7 | 2026-12-26 02:00 | 2026-12-26 08:00 |
| San Francisco | 0 | - | - |

## Largest day-to-day temperature changes

Change in daily average temperature from the day before, ended local dates only; a missing day breaks the pair. Model output; descriptive, not a health or weather advisory.

| City | Day | Change (C) |
| --- | --- | ---: |
| Chicago | 2026-12-24 | -13.82 |
| Newark | 2026-12-25 | -12.16 |
| New York | 2026-12-25 | -11.71 |
| Newark | 2026-12-16 | -10.77 |
| New York | 2026-12-16 | -10.1 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 52 | 0.995 |
| Chicago | New York | 52 | 0.327 |
| Chicago | Newark | 52 | 0.303 |
| Chicago | San Francisco | 52 | 0.118 |
| Newark | San Francisco | 52 | 0.036 |
| New York | San Francisco | 52 | 0.023 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-30 | 52 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-30 | 52 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-30 | 52 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-30 | 52 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 52 | 7.5 | 15.7 | 2026-12-23 |
| New York | 52 | 8.1 | 14.6 | 2026-12-23 |
| Newark | 52 | 8.8 | 16.2 | 2026-11-18 |
| San Francisco | 52 | 6.7 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 52 | 12 | 23.1% | 37.0 | 2026-12-24 |
| New York | 52 | 13 | 25.0% | 42.0 | 2026-11-26 |
| Newark | 52 | 12 | 23.1% | 40.0 | 2026-11-26 |
| San Francisco | 52 | 3 | 5.8% | 33.8 | 2026-12-29 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 52 | -0.137 | -7.0 |
| New York | 52 | -0.101 | -5.1 |
| Newark | 52 | -0.098 | -5.0 |
| San Francisco | 52 | -0.086 | -4.4 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 52 | 13 | 25.0% | 6.4 |
| New York | 52 | 13 | 25.0% | 19.8 |
| Newark | 52 | 14 | 26.9% | 18.6 |
| San Francisco | 52 | 21 | 40.4% | 12.3 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 52 | 20.2 | 29.4 |
| New York | 52 | 21.2 | 31.4 |
| Newark | 52 | 19.8 | 28.8 |
| San Francisco | 52 | 14.1 | 21.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Rain trigger levels

Completed days with a city-local rain total at or above each level. A parametric-insurance style question: how much does the count depend on the level picked? Levels are illustrative, not contract terms. Model output in a short window, so these are not gauge readings, payout events or probabilities.

| City | Completed days | 10 mm+ | 25 mm+ | 50 mm+ | Wettest day (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chicago | 52 | 4 | 0 | 0 | 14.8 |
| New York | 52 | 6 | 4 | 1 | 79.2 |
| Newark | 52 | 7 | 5 | 1 | 67.0 |
| San Francisco | 52 | 9 | 3 | 0 | 46.4 |

### Days close to a level

Completed days within 2 mm of a level. Just under means short by 2 mm or less; just over means at the level or less than 2 mm above. A difference of that size would move the day across. The 2 mm margin is illustrative, not a measured error. Cities and levels with none are left out.

| City | Level | Just under | Just over |
| --- | ---: | ---: | ---: |
| Chicago | 10 mm | 2 | 1 |
| New York | 10 mm | 1 | 1 |
| Newark | 10 mm | 1 | 1 |
| Newark | 25 mm | 0 | 1 |
| San Francisco | 10 mm | 1 | 2 |
| San Francisco | 25 mm | 0 | 1 |

### Same level, nearby places: Newark and New York

52 completed days with a total for both. A day reaching a level in only one place illustrates basis risk: a trigger read at one point can differ from another nearby. These are two model points, not gauges, and a short window.

| Level | Both | Newark only | New York only |
| ---: | ---: | ---: | ---: |
| 10 mm+ | 6 | 1 | 0 |
| 25 mm+ | 4 | 1 | 0 |
| 50 mm+ | 1 | 0 | 0 |

## Wind trigger levels

Completed days whose peak hourly wind speed reached each level. Levels are illustrative, not contract terms. This is modelled wind speed in a short window, not measured gusts, payout events or probabilities.

| City | Completed days | 25 km/h+ | 35 km/h+ | 45 km/h+ | Highest peak (km/h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chicago | 52 | 12 | 4 | 0 | 37.0 |
| New York | 52 | 13 | 5 | 0 | 42.0 |
| Newark | 52 | 12 | 3 | 0 | 40.0 |
| San Francisco | 52 | 3 | 0 | 0 | 33.8 |

### Same wind level, nearby places: Newark and New York

52 completed days with a peak for both. A day reaching a level in only one place illustrates basis risk. Modelled wind at two points, not measured gusts.

| Level | Both | Newark only | New York only |
| ---: | ---: | ---: | ---: |
| 25 km/h+ | 11 | 1 | 2 |
| 35 km/h+ | 3 | 0 | 2 |
| 45 km/h+ | 0 | 0 | 0 |

## Cold trigger levels

Completed days whose minimum temperature was at or below each level. Levels are illustrative, not contract terms. Modelled temperature in a short window, not station readings, payout events or probabilities.

| City | Completed days | 0 C or colder | -5 C or colder | -10 C or colder | Lowest minimum (C) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chicago | 52 | 28 | 4 | 0 | -7.6 |
| New York | 52 | 5 | 0 | 0 | -1.5 |
| Newark | 52 | 7 | 0 | 0 | -4.1 |
| San Francisco | 52 | 0 | 0 | 0 | 3.8 |

## Same cold level, nearby places: Newark and New York

52 completed days with a minimum for both. A level counts when the day's minimum is at or below it. A day reaching it in only one place illustrates basis risk. Levels are illustrative, not contract terms. Modelled temperature at two points, not station readings.

| Level | Both | Newark only | New York only |
| ---: | ---: | ---: | ---: |
| 0 C or colder | 5 | 2 | 0 |
| -5 C or colder | 0 | 0 | 0 |
| -10 C or colder | 0 | 0 | 0 |

## Wet day followed by a freeze

Consecutive completed days where the first had at least 1 mm of precipitation and the next had a minimum at or below 0 C. A screen for possible icy mornings, for example before looking at falls or missed appointments. It does not observe ice, and the hourly order and ground conditions are not considered. Model output.

| City | Day pairs checked | Wet first days | Followed by a freeze | Latest freeze morning |
| --- | ---: | ---: | ---: | --- |
| Chicago | 51 | 13 | 8 | 2026-12-28 |
| New York | 51 | 12 | 1 | 2026-12-26 |
| Newark | 51 | 13 | 2 | 2026-12-26 |
| San Francisco | 51 | 21 | 0 | - |

## 14-day heating degree day index

Heating degree days (base 18 C) added over every run of 14 consecutive completed days, the way a weather-derivative style index would be. It shows the range a strike would sit in. Windows overlap, the stored period is short and this is model output, so it is not a climate history or a price.

![14-day heating degree day total by city](hdd_index.png)

| City | Windows | Lowest | Median | Highest | Latest | Latest window ends |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Chicago | 39 | 151.2 | 183.3 | 239.9 | 230.2 | 2026-12-30 |
| New York | 39 | 106.2 | 128.3 | 176.7 | 176.7 | 2026-12-30 |
| Newark | 39 | 108.8 | 132.7 | 176.3 | 176.3 | 2026-12-30 |
| San Francisco | 39 | 74.4 | 98.1 | 122.9 | 112.5 | 2026-12-30 |

### Same index, nearby places: Newark minus New York

Difference in the 14-day heating degree day total over 39 shared windows. A contract settled on one point leaves this gap for someone at the other. Overlapping windows of model output, not station readings.

| Mean difference | Lowest | Highest | Latest | Latest window ends |
| ---: | ---: | ---: | ---: | --- |
| 2.9 | -0.7 | 6.7 | -0.4 | 2026-12-30 |

## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| San Francisco | 2026-12-31 | 10.4 | 12.1 | heavy rain | in progress (includes forecast hours) |
| San Francisco | 2026-12-29 | 25.5 | 33.8 | heavy rain | complete |
| New York | 2026-12-28 | 35.2 | 36.2 | heavy rain | complete |
| Newark | 2026-12-28 | 38.6 | 36.5 | heavy rain | complete |
| San Francisco | 2026-12-28 | 20.2 | 16.8 | heavy rain | complete |
| San Francisco | 2026-12-26 | 37.2 | 22.5 | heavy rain | complete |
| New York | 2026-12-24 | 79.2 | 41.6 | heavy rain | complete |
| Newark | 2026-12-24 | 67.0 | 39.2 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
