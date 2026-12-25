# Weather Warehouse - daily dashboard

Generated 2026-12-25 20:02 UTC.

Model output, not station readings. Rows marked in progress include forecast hours, so their averages, extremes and totals can still change. Ended days can still have missing hours: `hourly_values` counts the hourly rows held, not observations.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hourly_values | day_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-25 | -3.53 | -7.2 | 0.4 | 0.0 | 28.7 | 24 | in progress (includes forecast hours) |
| New York | 2026-12-25 | 3.96 | 0.0 | 13.9 | 4.4 | 29.7 | 24 | in progress (includes forecast hours) |
| Newark | 2026-12-25 | 3.89 | -0.0 | 13.2 | 4.1 | 26.7 | 24 | in progress (includes forecast hours) |
| San Francisco | 2026-12-25 | 11.44 | 8.5 | 13.4 | 3.6 | 14.5 | 24 | in progress (includes forecast hours) |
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
| Newark | 2026-12-20 | 1.97 | -4.1 | 7.2 | 0.0 | 18.7 | 24 | ended |
| San Francisco | 2026-12-20 | 10.3 | 7.3 | 15.1 | 7.2 | 24.6 | 24 | ended |
| Chicago | 2026-12-19 | -1.29 | -6.9 | 2.7 | 0.0 | 26.7 | 24 | ended |
| New York | 2026-12-19 | 1.98 | -0.4 | 4.5 | 0.0 | 15.8 | 24 | ended |
| Newark | 2026-12-19 | 2.12 | -0.2 | 4.9 | 0.0 | 14.5 | 24 | ended |
| San Francisco | 2026-12-19 | 10.2 | 6.6 | 15.4 | 0.0 | 10.5 | 24 | ended |
| Chicago | 2026-12-18 | -0.9 | -4.5 | 1.0 | 0.0 | 15.9 | 24 | ended |
| New York | 2026-12-18 | 3.42 | -0.2 | 7.9 | 0.0 | 16.1 | 24 | ended |

## Heat / cold exposure (completed days)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold, for ended city-local days only, so later forecast hours are not counted. An ended day may have missing hours. Model output; illustrative thresholds, not clinical guidance.

| city | days | first day | last day | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 9 | 2026-12-16 | 2026-12-24 | 0 | 109 | 0.0 | 329.7 |
| New York | 9 | 2026-12-16 | 2026-12-24 | 0 | 17 | 0.0 | 12.7 |
| Newark | 9 | 2026-12-16 | 2026-12-24 | 0 | 19 | 0.0 | 27.5 |
| San Francisco | 9 | 2026-12-16 | 2026-12-24 | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Chicago | 2026-12-24 | -5.32 | -2.47 |
| San Francisco | 2026-11-11 | 16.03 | 2.35 |
| San Francisco | 2026-11-12 | 15.78 | 2.22 |
| San Francisco | 2026-11-10 | 15.73 | 2.19 |
| Newark | 2026-12-15 | 16.37 | 2.15 |
| Newark | 2026-12-24 | 16.36 | 2.15 |
| Chicago | 2026-11-21 | 12.69 | 2.06 |
| Chicago | 2026-12-16 | -3.79 | -2.04 |

## Precipitation

Model output in mm for ended city-local days. The chart also shows the day in progress, which includes forecast hours and is not in this table. Check the day counts before comparing cities.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) | days counted | first day | last day |
| --- | ---: | ---: | ---: | --- | --- |
| New York | 215.8 | 10 | 46 | 2026-11-09 | 2026-12-24 |
| Newark | 214.3 | 11 | 46 | 2026-11-09 | 2026-12-24 |
| San Francisco | 172.6 | 17 | 46 | 2026-11-09 | 2026-12-24 |
| Chicago | 84.9 | 12 | 46 | 2026-11-09 | 2026-12-24 |

## City leaders, 2026-12-24 (latest day complete in every city)

Model output, not station readings.

- Warmest high: Newark (17.7 C)
- Coldest low: Chicago (-7.2 C)
- Wettest: New York (79.2 mm)
- Windiest: New York (41.6 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). Rows returned by the last successful fetch include any overlapping hours. The latest hour held is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Rows returned | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | ---: | --- |
| Chicago | 2026-12-25 15:02:55.073358 | 0.0 | 192 | 0 | 2026-12-25 23:00:00 |
| New York | 2026-12-25 15:02:55.073358 | 0.0 | 192 | 0 | 2026-12-25 23:00:00 |
| Newark | 2026-12-25 15:02:55.073358 | 0.0 | 192 | 0 | 2026-12-25 23:00:00 |
| San Francisco | 2026-12-25 15:02:55.073358 | 0.0 | 192 | 0 | 2026-12-25 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Streak at latest stored ended date (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 1 | 8 |
| New York | 0 | 12 |
| Newark | 0 | 12 |
| San Francisco | 0 | 16 |

## Freeze-thaw days

Completed days with a low at or below 0 C and a high above it. Model output; a plain temperature screen that could prompt a look at property or road exposure, not a measure of damage.

| City | Freeze-thaw days | Days checked | Days skipped (missing low or high) | Latest |
| --- | ---: | ---: | ---: | --- |
| Chicago | 22 | 46 | 0 | 2026-12-23 |
| Newark | 6 | 46 | 0 | 2026-12-20 |
| New York | 4 | 46 | 0 | 2026-12-20 |
| San Francisco | 0 | 46 | 0 | - |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-24 | -5.32 | 46 |
| New York | 2026-12-24 | 15.94 | 2026-12-19 | 1.98 | 46 |
| Newark | 2026-12-15 | 16.37 | 2026-12-20 | 1.97 | 46 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-23 | 7.28 | 46 |

## Week over week temperature

Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. Cities with a missing date or temperature in those windows are omitted. Ended dates do not guarantee full hourly coverage. The minimum is the fewest stored hourly rows on any one date in either window. Two short windows of model output, not a climate trend.

| City | Latest local dates | Mean (C) | Previous local dates | Mean (C) | Change (C) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-18 to 2026-12-24 | 2.4 | 2026-12-11 to 2026-12-17 | 0.62 | +1.77 | 24 |
| New York | 2026-12-18 to 2026-12-24 | 6.62 | 2026-12-11 to 2026-12-17 | 8.36 | -1.74 | 24 |
| Newark | 2026-12-18 to 2026-12-24 | 6.72 | 2026-12-11 to 2026-12-17 | 8.1 | -1.38 | 24 |
| San Francisco | 2026-12-18 to 2026-12-24 | 8.99 | 2026-12-11 to 2026-12-17 | 9.53 | -0.54 | 24 |

## Week over week precipitation

Totals for the latest 7 ended local dates vs the 7 before. Model output; rain is uneven, so two weeks are not a trend. The minimum is the fewest hourly rows on any date in either window.

| City | Latest local dates | Total (mm) | Previous local dates | Total (mm) | Change (mm) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-18 to 2026-12-24 | 13.7 | 2026-12-11 to 2026-12-17 | 10.0 | +3.7 | 24 |
| New York | 2026-12-18 to 2026-12-24 | 79.2 | 2026-12-11 to 2026-12-17 | 40.1 | +39.1 | 24 |
| Newark | 2026-12-18 to 2026-12-24 | 67.8 | 2026-12-11 to 2026-12-17 | 35.1 | +32.7 | 24 |
| San Francisco | 2026-12-18 to 2026-12-24 | 26.3 | 2026-12-11 to 2026-12-17 | 0.0 | +26.3 | 24 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Days with under 24 hourly values | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 46 | 0 | 625.0 | 0.0 |
| New York | 46 | 0 | 424.3 | 0.0 |
| Newark | 46 | 0 | 433.1 | 0.0 |
| San Francisco | 46 | 0 | 317.7 | 0.0 |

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
| Chicago | 45 | 2.41 | 13.82 | 2026-12-24 |
| New York | 45 | 2.9 | 10.1 | 2026-12-16 |
| Newark | 45 | 2.95 | 10.77 | 2026-12-16 |
| San Francisco | 45 | 0.8 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 46 | 23 | 50.0% | -7.6 | 2026-12-16 |
| New York | 46 | 4 | 8.7% | -1.5 | 2026-12-20 |
| Newark | 46 | 6 | 13.0% | -4.1 | 2026-12-20 |
| San Francisco | 46 | 0 | 0.0% | 3.8 | 2026-12-23 |

## Longest spell at or below 0 C

Consecutive hourly values on ended local dates; a missing hour ends a spell. Local times, start and end hours inclusive. Model output; an illustrative cold-exposure view, not an advisory.

| City | Hours | First hour | Last hour |
| --- | ---: | --- | --- |
| Chicago | 26 | 2026-12-23 22:00 | 2026-12-24 23:00 |
| New York | 12 | 2026-12-19 22:00 | 2026-12-20 09:00 |
| Newark | 10 | 2026-12-20 00:00 | 2026-12-20 09:00 |
| San Francisco | 0 | - | - |

## Largest day-to-day temperature changes

Change in daily average temperature from the day before, ended local dates only; a missing day breaks the pair. Model output; descriptive, not a health or weather advisory.

| City | Day | Change (C) |
| --- | --- | ---: |
| Chicago | 2026-12-24 | -13.82 |
| Newark | 2026-12-16 | -10.77 |
| New York | 2026-12-16 | -10.1 |
| New York | 2026-11-24 | -8.59 |
| Newark | 2026-11-24 | -8.42 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 46 | 0.995 |
| Chicago | New York | 46 | 0.261 |
| Chicago | Newark | 46 | 0.237 |
| Chicago | San Francisco | 46 | 0.125 |
| Newark | San Francisco | 46 | 0.043 |
| New York | San Francisco | 46 | 0.031 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-24 | 46 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-24 | 46 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-24 | 46 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-24 | 46 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 46 | 7.7 | 15.7 | 2026-12-23 |
| New York | 46 | 8.2 | 14.6 | 2026-12-23 |
| Newark | 46 | 9.0 | 16.2 | 2026-11-18 |
| San Francisco | 46 | 7.0 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 46 | 11 | 23.9% | 37.0 | 2026-12-24 |
| New York | 46 | 11 | 23.9% | 42.0 | 2026-11-26 |
| Newark | 46 | 10 | 21.7% | 40.0 | 2026-11-26 |
| San Francisco | 46 | 1 | 2.2% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 46 | -0.139 | -6.3 |
| New York | 46 | -0.071 | -3.2 |
| Newark | 46 | -0.069 | -3.1 |
| San Francisco | 46 | -0.125 | -5.6 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 46 | 12 | 26.1% | 6.8 |
| New York | 46 | 10 | 21.7% | 21.4 |
| Newark | 46 | 11 | 23.9% | 19.4 |
| San Francisco | 46 | 17 | 37.0% | 10.2 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 46 | 20.4 | 33.5 |
| New York | 46 | 20.7 | 31.3 |
| Newark | 46 | 19.3 | 28.8 |
| San Francisco | 46 | 13.2 | 20.5 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| New York | 2026-12-24 | 79.2 | 41.6 | heavy rain | complete |
| Newark | 2026-12-24 | 67.0 | 39.2 | heavy rain | complete |
| Chicago | 2026-12-23 | 12.9 | 35.9 | heavy rain | complete |
| San Francisco | 2026-12-21 | 11.6 | 14.3 | heavy rain | complete |
| New York | 2026-12-14 | 30.4 | 40.8 | heavy rain | complete |
| Newark | 2026-12-14 | 25.3 | 25.6 | heavy rain | complete |
| Newark | 2026-12-07 | 17.0 | 34.7 | heavy rain | complete |
| Chicago | 2026-12-06 | 14.8 | 24.6 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
