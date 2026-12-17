# Weather Warehouse - daily dashboard

Generated 2026-12-17 15:04 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-17 | -0.45 | -1.8 | 1.7 | 0.4 | 15.4 | 24 |
| New York | 2026-12-17 | 2.28 | 0.3 | 5.0 | 0.0 | 16.7 | 24 |
| Newark | 2026-12-17 | 2.17 | -0.0 | 5.3 | 0.0 | 14.3 | 24 |
| San Francisco | 2026-12-17 | 10.16 | 7.0 | 14.5 | 0.0 | 10.8 | 24 |
| Chicago | 2026-12-16 | -3.79 | -7.6 | 0.5 | 0.0 | 16.5 | 24 |
| New York | 2026-12-16 | 5.58 | 2.1 | 11.6 | 6.1 | 31.3 | 24 |
| Newark | 2026-12-16 | 5.6 | 2.0 | 11.6 | 8.0 | 28.8 | 24 |
| San Francisco | 2026-12-16 | 9.31 | 5.1 | 14.3 | 0.0 | 11.3 | 24 |
| Chicago | 2026-12-15 | -1.71 | -4.5 | 0.1 | 0.4 | 13.1 | 24 |
| New York | 2026-12-15 | 15.68 | 12.0 | 17.1 | 3.6 | 20.3 | 24 |
| Newark | 2026-12-15 | 16.37 | 11.7 | 18.0 | 1.8 | 12.6 | 24 |
| San Francisco | 2026-12-15 | 10.15 | 7.4 | 14.9 | 0.0 | 10.9 | 24 |
| Chicago | 2026-12-14 | 0.19 | -1.0 | 1.6 | 8.0 | 23.2 | 24 |
| New York | 2026-12-14 | 13.59 | 9.0 | 17.0 | 30.4 | 40.8 | 24 |
| Newark | 2026-12-14 | 12.69 | 8.1 | 17.1 | 25.3 | 25.6 | 24 |
| San Francisco | 2026-12-14 | 10.03 | 5.3 | 16.8 | 0.0 | 10.5 | 24 |
| Chicago | 2026-12-13 | 1.91 | -0.8 | 5.6 | 0.0 | 22.1 | 24 |
| New York | 2026-12-13 | 7.61 | 1.7 | 13.2 | 0.0 | 19.1 | 24 |
| Newark | 2026-12-13 | 6.8 | -0.1 | 13.6 | 0.0 | 17.5 | 24 |
| San Francisco | 2026-12-13 | 8.73 | 5.0 | 14.7 | 0.0 | 7.2 | 24 |
| Chicago | 2026-12-12 | 6.95 | 1.8 | 13.2 | 0.8 | 33.5 | 24 |
| New York | 2026-12-12 | 6.15 | 3.1 | 9.5 | 0.0 | 23.3 | 24 |
| Newark | 2026-12-12 | 5.71 | 2.1 | 9.9 | 0.0 | 20.8 | 24 |
| San Francisco | 2026-12-12 | 9.0 | 5.3 | 14.0 | 0.0 | 9.0 | 24 |
| Chicago | 2026-12-11 | 1.45 | -1.7 | 5.4 | 0.0 | 17.4 | 24 |
| New York | 2026-12-11 | 7.25 | 4.6 | 10.3 | 0.0 | 19.6 | 24 |
| Newark | 2026-12-11 | 6.98 | 4.4 | 10.5 | 0.0 | 19.0 | 24 |
| San Francisco | 2026-12-11 | 9.54 | 7.3 | 12.8 | 0.0 | 10.3 | 24 |
| Chicago | 2026-12-10 | 1.92 | -0.6 | 6.1 | 0.0 | 18.1 | 24 |
| New York | 2026-12-10 | 6.68 | 2.8 | 10.6 | 0.0 | 11.0 | 24 |

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 107 | 0.0 | 173.4 |
| New York | 0 | 0 | 0.0 | 0.0 |
| Newark | 0 | 4 | 0.0 | 0.1 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Chicago | 2026-12-16 | -3.79 | -2.43 |
| Newark | 2026-12-15 | 16.37 | 2.31 |
| San Francisco | 2026-11-11 | 16.03 | 2.2 |
| Chicago | 2026-11-21 | 12.69 | 2.14 |
| San Francisco | 2026-11-12 | 15.78 | 2.07 |
| San Francisco | 2026-11-10 | 15.73 | 2.04 |
| Newark | 2026-11-23 | 15.54 | 2.02 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| Newark | 146.5 | 10 |
| San Francisco | 146.3 | 14 |
| New York | 136.6 | 9 |
| Chicago | 70.8 | 11 |

## City leaders, 2026-12-16 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (14.3 C)
- Coldest low: Chicago (-7.6 C)
- Wettest: Newark (8.0 mm)
- Windiest: New York (31.3 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-17 10:04:26.882765 | 0.0 | 0 | 2026-12-17 23:00:00 |
| New York | 2026-12-17 10:04:26.882765 | 0.0 | 0 | 2026-12-17 23:00:00 |
| Newark | 2026-12-17 10:04:26.882765 | 0.0 | 0 | 2026-12-17 23:00:00 |
| San Francisco | 2026-12-17 10:04:26.882765 | 0.0 | 0 | 2026-12-17 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 2 | 7 |
| New York | 0 | 12 |
| Newark | 0 | 12 |
| San Francisco | 13 | 13 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-16 | -3.79 | 38 |
| New York | 2026-12-15 | 15.68 | 2026-11-25 | 3.47 | 38 |
| Newark | 2026-12-15 | 16.37 | 2026-11-25 | 3.49 | 38 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-10 | 8.48 | 38 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 0.99 | 6.28 | -5.29 |
| New York | 8.93 | 9.73 | -0.79 |
| Newark | 8.61 | 9.19 | -0.58 |
| San Francisco | 9.32 | 9.71 | -0.39 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 38 | 497.1 | 0.0 |
| New York | 38 | 329.3 | 0.0 |
| Newark | 38 | 338.7 | 0.0 |
| San Francisco | 38 | 246.6 | 0.0 |

## Wettest completed days

Model output, current window only.

| City | Day | Precip (mm) |
| --- | --- | ---: |
| San Francisco | 2026-11-18 | 46.4 |
| Newark | 2026-11-26 | 43.5 |
| New York | 2026-11-26 | 40.8 |
| Newark | 2026-11-12 | 31.3 |
| New York | 2026-12-14 | 30.4 |

## Windiest completed days

Maximum hourly wind speed. Model output, current window only.

| City | Day | Max wind (km/h) |
| --- | --- | ---: |
| New York | 2026-11-26 | 42.0 |
| New York | 2026-12-14 | 40.8 |
| Newark | 2026-11-26 | 40.0 |
| New York | 2026-12-07 | 39.3 |
| Chicago | 2026-11-27 | 36.7 |

## Day-to-day temperature volatility

Mean absolute change in daily average temperature between consecutive completed days. Model output, current window only.

| City | Day pairs | Mean change (C) | Largest swing (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 37 | 2.09 | 7.83 | 2026-11-23 |
| New York | 37 | 2.82 | 10.1 | 2026-12-16 |
| Newark | 37 | 2.87 | 10.77 | 2026-12-16 |
| San Francisco | 37 | 0.8 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 38 | 16 | 42.1% | -7.6 | 2026-12-16 |
| New York | 38 | 1 | 2.6% | -0.1 | 2026-11-25 |
| Newark | 38 | 2 | 5.3% | -0.3 | 2026-11-25 |
| San Francisco | 38 | 0 | 0.0% | 5.0 | 2026-12-13 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 38 | 0.994 |
| Chicago | New York | 38 | 0.325 |
| Chicago | Newark | 38 | 0.303 |
| Chicago | San Francisco | 38 | 0.117 |
| Newark | San Francisco | 38 | -0.023 |
| New York | San Francisco | 38 | -0.061 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-16 | 38 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-16 | 38 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-16 | 38 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-16 | 38 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 38 | 7.7 | 13.5 | 2026-11-20 |
| New York | 38 | 8.4 | 14.0 | 2026-11-20 |
| Newark | 38 | 9.3 | 16.2 | 2026-11-18 |
| San Francisco | 38 | 6.9 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 38 | 8 | 21.1% | 36.7 | 2026-11-26 |
| New York | 38 | 8 | 21.1% | 42.0 | 2026-11-26 |
| Newark | 38 | 8 | 21.1% | 40.0 | 2026-11-26 |
| San Francisco | 38 | 1 | 2.6% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 38 | -0.155 | -5.8 |
| New York | 38 | -0.035 | -1.3 |
| Newark | 38 | -0.042 | -1.6 |
| San Francisco | 38 | -0.139 | -5.2 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 38 | 11 | 28.9% | 6.3 |
| New York | 38 | 9 | 23.7% | 15.0 |
| Newark | 38 | 10 | 26.3% | 14.7 |
| San Francisco | 38 | 14 | 36.8% | 10.4 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 38 | 19.7 | 29.4 |
| New York | 38 | 20.3 | 31.3 |
| Newark | 38 | 19.0 | 28.8 |
| San Francisco | 38 | 13.0 | 20.5 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| New York | 2026-12-14 | 30.4 | 40.8 | heavy rain | complete |
| Newark | 2026-12-14 | 25.3 | 25.6 | heavy rain | complete |
| Newark | 2026-12-07 | 17.0 | 34.7 | heavy rain | complete |
| Chicago | 2026-12-06 | 14.8 | 24.6 | heavy rain | complete |
| San Francisco | 2026-12-03 | 18.4 | 16.4 | heavy rain | complete |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |
| San Francisco | 2026-11-29 | 15.1 | 20.5 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
