# Weather Warehouse - daily dashboard

Generated 2026-12-27 20:07 UTC.

Model output, not station readings. Rows marked in progress include forecast hours, so their averages, extremes and totals can still change. Ended days can still have missing hours: `hourly_values` counts the hourly rows held, not observations.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hourly_values | day_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-27 | 2.94 | 0.7 | 5.8 | 1.1 | 14.3 | 24 | in progress (includes forecast hours) |
| New York | 2026-12-27 | 4.25 | 0.8 | 8.0 | 0.0 | 15.0 | 24 | in progress (includes forecast hours) |
| Newark | 2026-12-27 | 3.94 | 0.5 | 8.0 | 0.0 | 13.0 | 24 | in progress (includes forecast hours) |
| San Francisco | 2026-12-27 | 10.23 | 7.4 | 13.1 | 0.0 | 11.6 | 24 | in progress (includes forecast hours) |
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
| Newark | 2026-12-24 | 16.36 | 15.1 | 17.7 | 67.0 | 39.2 | 24 | ended |
| San Francisco | 2026-12-24 | 9.06 | 5.0 | 12.4 | 7.5 | 14.3 | 24 | ended |
| Chicago | 2026-12-23 | 8.5 | -2.8 | 12.9 | 12.9 | 35.9 | 24 | ended |
| New York | 2026-12-23 | 10.81 | 2.1 | 16.7 | 0.0 | 27.4 | 24 | ended |
| Newark | 2026-12-23 | 10.35 | 2.6 | 15.7 | 0.8 | 21.8 | 24 | ended |
| San Francisco | 2026-12-23 | 7.28 | 3.8 | 12.3 | 0.0 | 10.6 | 24 | ended |
| Chicago | 2026-12-22 | 10.28 | 4.3 | 12.8 | 0.8 | 23.4 | 24 | ended |
| New York | 2026-12-22 | 4.11 | 0.4 | 8.4 | 0.0 | 11.0 | 24 | ended |
| Newark | 2026-12-22 | 4.69 | 0.6 | 8.9 | 0.0 | 11.5 | 24 | ended |
| San Francisco | 2026-12-22 | 7.82 | 5.2 | 12.0 | 0.0 | 12.7 | 24 | ended |
| Chicago | 2026-12-21 | 2.71 | -1.0 | 6.4 | 0.0 | 21.7 | 24 | ended |
| New York | 2026-12-21 | 7.58 | 4.6 | 12.3 | 0.0 | 29.9 | 24 | ended |
| Newark | 2026-12-21 | 8.02 | 5.0 | 12.5 | 0.0 | 27.8 | 24 | ended |
| San Francisco | 2026-12-21 | 8.47 | 6.2 | 12.0 | 11.6 | 14.3 | 24 | ended |
| Chicago | 2026-12-20 | 2.79 | -0.1 | 8.0 | 0.0 | 14.8 | 24 | ended |
| New York | 2026-12-20 | 2.5 | -1.5 | 6.8 | 0.0 | 19.8 | 24 | ended |

## Heat / cold exposure (completed days)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold, for ended city-local days only, so later forecast hours are not counted. An ended day may have missing hours. Model output; illustrative thresholds, not clinical guidance.

| city | days | first day | last day | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 11 | 2026-12-16 | 2026-12-26 | 0 | 130 | 0.0 | 411.6 |
| New York | 11 | 2026-12-16 | 2026-12-26 | 0 | 22 | 0.0 | 13.4 |
| Newark | 11 | 2026-12-16 | 2026-12-26 | 0 | 26 | 0.0 | 28.9 |
| San Francisco | 11 | 2026-12-16 | 2026-12-26 | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| San Francisco | 2026-11-11 | 16.03 | 2.39 |
| Chicago | 2026-12-24 | -5.32 | -2.37 |
| San Francisco | 2026-11-12 | 15.78 | 2.25 |
| San Francisco | 2026-11-10 | 15.73 | 2.23 |
| Newark | 2026-12-15 | 16.37 | 2.18 |
| Newark | 2026-12-24 | 16.36 | 2.17 |
| Chicago | 2026-11-21 | 12.69 | 2.08 |

## Precipitation

Model output in mm for ended city-local days. The chart also shows the day in progress, which includes forecast hours and is not in this table. Check the day counts before comparing cities.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) | days counted | first day | last day |
| --- | ---: | ---: | ---: | --- | --- |
| New York | 220.2 | 11 | 48 | 2026-11-09 | 2026-12-26 |
| Newark | 218.4 | 12 | 48 | 2026-11-09 | 2026-12-26 |
| San Francisco | 213.4 | 19 | 48 | 2026-11-09 | 2026-12-26 |
| Chicago | 84.9 | 12 | 48 | 2026-11-09 | 2026-12-26 |

## City leaders, 2026-12-26 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (14.2 C)
- Coldest low: New York (-0.4 C)
- Wettest: San Francisco (37.2 mm)
- Windiest: San Francisco (22.5 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). Rows returned by the last successful fetch include any overlapping hours. The latest hour held is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Rows returned | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | ---: | --- |
| Chicago | 2026-12-27 15:07:19.782896 | 0.0 | 192 | 0 | 2026-12-27 23:00:00 |
| New York | 2026-12-27 15:07:19.782896 | 0.0 | 192 | 0 | 2026-12-27 23:00:00 |
| Newark | 2026-12-27 15:07:19.782896 | 0.0 | 192 | 0 | 2026-12-27 23:00:00 |
| San Francisco | 2026-12-27 15:07:19.782896 | 0.0 | 192 | 0 | 2026-12-27 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Streak at latest stored ended date (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 3 | 8 |
| New York | 1 | 12 |
| Newark | 1 | 12 |
| San Francisco | 0 | 16 |

## Freeze-thaw days

Completed days with a low at or below 0 C and a high above it. Model output; a plain temperature screen that could prompt a look at property or road exposure, not a measure of damage. The last column counts those days with at least 1 mm of precipitation; it does not show whether the wet and the freezing hours overlapped.

| City | Freeze-thaw days | Days checked | Days skipped (missing low or high) | Latest | With 1 mm+ precipitation |
| --- | ---: | ---: | ---: | --- | ---: |
| Chicago | 23 | 48 | 0 | 2026-12-25 | 3 |
| Newark | 7 | 48 | 0 | 2026-12-26 | 0 |
| New York | 5 | 48 | 0 | 2026-12-26 | 0 |
| San Francisco | 0 | 48 | 0 | - | 0 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-24 | -5.32 | 48 |
| New York | 2026-12-24 | 15.94 | 2026-12-19 | 1.98 | 48 |
| Newark | 2026-12-15 | 16.37 | 2026-12-20 | 1.97 | 48 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-23 | 7.28 | 48 |

## Week over week temperature

Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. Cities with a missing date or temperature in those windows are omitted. Ended dates do not guarantee full hourly coverage. The minimum is the fewest stored hourly rows on any one date in either window. Two short windows of model output, not a climate trend.

| City | Latest local dates | Mean (C) | Previous local dates | Mean (C) | Change (C) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-20 to 2026-12-26 | 2.62 | 2026-12-13 to 2026-12-19 | -0.89 | +3.51 | 24 |
| New York | 2026-12-20 to 2026-12-26 | 6.91 | 2026-12-13 to 2026-12-19 | 7.22 | -0.31 | 24 |
| Newark | 2026-12-20 to 2026-12-26 | 6.98 | 2026-12-13 to 2026-12-19 | 7.09 | -0.11 | 24 |
| San Francisco | 2026-12-20 to 2026-12-26 | 9.37 | 2026-12-13 to 2026-12-19 | 9.75 | -0.37 | 24 |

## Week over week heating degree days (base 18 C)

Same two 7-day windows of ended local dates. A higher total means colder days relative to the illustrative base, a rough proxy for heating need. It is not an energy use or cost figure.

| City | Latest window | Previous window | Change | Min. hours on any date |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 107.6 | 132.2 | -24.6 | 24 |
| New York | 77.6 | 75.5 | +2.1 | 24 |
| Newark | 77.1 | 76.3 | +0.8 | 24 |
| San Francisco | 60.4 | 57.8 | +2.6 | 24 |

## Week over week precipitation

Totals for the latest 7 ended local dates vs the 7 before. Model output; rain is uneven, so two weeks are not a trend. The minimum is the fewest hourly rows on any date in either window.

| City | Latest local dates | Total (mm) | Previous local dates | Total (mm) | Change (mm) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-20 to 2026-12-26 | 13.7 | 2026-12-13 to 2026-12-19 | 9.2 | +4.5 | 24 |
| New York | 2026-12-20 to 2026-12-26 | 83.6 | 2026-12-13 to 2026-12-19 | 40.1 | +43.5 | 24 |
| Newark | 2026-12-20 to 2026-12-26 | 71.9 | 2026-12-13 to 2026-12-19 | 35.1 | +36.8 | 24 |
| San Francisco | 2026-12-20 to 2026-12-26 | 67.1 | 2026-12-13 to 2026-12-19 | 0.0 | +67.1 | 24 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Days with under 24 hourly values | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 48 | 0 | 661.6 | 0.0 |
| New York | 48 | 0 | 452.8 | 0.0 |
| Newark | 48 | 0 | 461.6 | 0.0 |
| San Francisco | 48 | 0 | 331.0 | 0.0 |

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
| Chicago | 47 | 2.48 | 13.82 | 2026-12-24 |
| New York | 47 | 3.05 | 11.71 | 2026-12-25 |
| Newark | 47 | 3.1 | 12.16 | 2026-12-25 |
| San Francisco | 47 | 0.82 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 48 | 24 | 50.0% | -7.6 | 2026-12-16 |
| New York | 48 | 5 | 10.4% | -1.5 | 2026-12-20 |
| Newark | 48 | 7 | 14.6% | -4.1 | 2026-12-20 |
| San Francisco | 48 | 0 | 0.0% | 3.8 | 2026-12-23 |

## Longest spell at or below 0 C

Consecutive hourly values on ended local dates; a missing hour ends a spell. Local times, start and end hours inclusive. Model output; an illustrative cold-exposure view, not an advisory.

| City | Hours | First hour | Last hour |
| --- | ---: | --- | --- |
| Chicago | 47 | 2026-12-23 22:00 | 2026-12-25 20:00 |
| New York | 12 | 2026-12-19 22:00 | 2026-12-20 09:00 |
| Newark | 10 | 2026-12-20 00:00 | 2026-12-20 09:00 |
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
| New York | Newark | 48 | 0.995 |
| Chicago | New York | 48 | 0.296 |
| Chicago | Newark | 48 | 0.272 |
| Chicago | San Francisco | 48 | 0.123 |
| Newark | San Francisco | 48 | 0.035 |
| New York | San Francisco | 48 | 0.022 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-26 | 48 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-26 | 48 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-26 | 48 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-26 | 48 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 48 | 7.7 | 15.7 | 2026-12-23 |
| New York | 48 | 8.3 | 14.6 | 2026-12-23 |
| Newark | 48 | 9.1 | 16.2 | 2026-11-18 |
| San Francisco | 48 | 6.9 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 48 | 12 | 25.0% | 37.0 | 2026-12-24 |
| New York | 48 | 12 | 25.0% | 42.0 | 2026-11-26 |
| Newark | 48 | 11 | 22.9% | 40.0 | 2026-11-26 |
| San Francisco | 48 | 1 | 2.1% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 48 | -0.146 | -6.8 |
| New York | 48 | -0.088 | -4.1 |
| Newark | 48 | -0.085 | -4.0 |
| San Francisco | 48 | -0.109 | -5.1 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 48 | 12 | 25.0% | 6.8 |
| New York | 48 | 11 | 22.9% | 19.9 |
| Newark | 48 | 12 | 25.0% | 18.1 |
| San Francisco | 48 | 19 | 39.6% | 11.2 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 48 | 20.6 | 33.5 |
| New York | 48 | 20.9 | 31.4 |
| Newark | 48 | 19.4 | 28.8 |
| San Francisco | 48 | 13.4 | 20.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Rain trigger levels

Completed days with a city-local rain total at or above each level. A parametric-insurance style question: how much does the count depend on the level picked? Levels are illustrative, not contract terms. Model output in a short window, so these are not gauge readings, payout events or probabilities.

| City | Completed days | 10 mm+ | 25 mm+ | 50 mm+ | Wettest day (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chicago | 48 | 4 | 0 | 0 | 14.8 |
| New York | 48 | 5 | 3 | 1 | 79.2 |
| Newark | 48 | 6 | 4 | 1 | 67.0 |
| San Francisco | 48 | 7 | 2 | 0 | 46.4 |

### Same level, nearby places: Newark and New York

48 completed days with a total for both. A day reaching a level in only one place illustrates basis risk: a trigger read at one point can differ from another nearby. These are two model points, not gauges, and a short window.

| Level | Both | Newark only | New York only |
| ---: | ---: | ---: | ---: |
| 10 mm+ | 5 | 1 | 0 |
| 25 mm+ | 3 | 1 | 0 |
| 50 mm+ | 1 | 0 | 0 |

## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| San Francisco | 2026-12-26 | 37.2 | 22.5 | heavy rain | complete |
| New York | 2026-12-24 | 79.2 | 41.6 | heavy rain | complete |
| Newark | 2026-12-24 | 67.0 | 39.2 | heavy rain | complete |
| Chicago | 2026-12-23 | 12.9 | 35.9 | heavy rain | complete |
| San Francisco | 2026-12-21 | 11.6 | 14.3 | heavy rain | complete |
| New York | 2026-12-14 | 30.4 | 40.8 | heavy rain | complete |
| Newark | 2026-12-14 | 25.3 | 25.6 | heavy rain | complete |
| Newark | 2026-12-07 | 17.0 | 34.7 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
