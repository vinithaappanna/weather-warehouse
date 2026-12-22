# Weather Warehouse - daily dashboard

Generated 2026-12-22 20:06 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-22 | 10.31 | 4.3 | 12.9 | 0.8 | 23.8 | 24 |
| New York | 2026-12-22 | 3.64 | 0.4 | 8.0 | 0.0 | 10.5 | 24 |
| Newark | 2026-12-22 | 3.96 | 0.6 | 8.9 | 0.0 | 11.5 | 24 |
| San Francisco | 2026-12-22 | 7.72 | 5.2 | 11.1 | 0.0 | 12.7 | 24 |
| Chicago | 2026-12-21 | 2.71 | -1.0 | 6.4 | 0.0 | 21.7 | 24 |
| New York | 2026-12-21 | 7.58 | 4.6 | 12.3 | 0.0 | 29.9 | 24 |
| Newark | 2026-12-21 | 8.02 | 5.0 | 12.5 | 0.0 | 27.8 | 24 |
| San Francisco | 2026-12-21 | 8.47 | 6.2 | 12.0 | 11.6 | 14.3 | 24 |
| Chicago | 2026-12-20 | 2.79 | -0.1 | 8.0 | 0.0 | 14.8 | 24 |
| New York | 2026-12-20 | 2.5 | -1.5 | 6.8 | 0.0 | 19.8 | 24 |
| Newark | 2026-12-20 | 1.97 | -4.1 | 7.2 | 0.0 | 18.7 | 24 |
| San Francisco | 2026-12-20 | 10.3 | 7.3 | 15.1 | 7.2 | 24.6 | 24 |
| Chicago | 2026-12-19 | -1.29 | -6.9 | 2.7 | 0.0 | 26.7 | 24 |
| New York | 2026-12-19 | 1.98 | -0.4 | 4.5 | 0.0 | 15.8 | 24 |
| Newark | 2026-12-19 | 2.12 | -0.2 | 4.9 | 0.0 | 14.5 | 24 |
| San Francisco | 2026-12-19 | 10.2 | 6.6 | 15.4 | 0.0 | 10.5 | 24 |
| Chicago | 2026-12-18 | -0.9 | -4.5 | 1.0 | 0.0 | 15.9 | 24 |
| New York | 2026-12-18 | 3.42 | -0.2 | 7.9 | 0.0 | 16.1 | 24 |
| Newark | 2026-12-18 | 3.52 | -0.5 | 8.7 | 0.0 | 15.5 | 24 |
| San Francisco | 2026-12-18 | 9.83 | 6.5 | 15.3 | 0.0 | 10.9 | 24 |
| Chicago | 2026-12-17 | -0.63 | -1.8 | 0.5 | 0.8 | 15.3 | 24 |
| New York | 2026-12-17 | 2.67 | 0.3 | 5.8 | 0.0 | 16.7 | 24 |
| Newark | 2026-12-17 | 2.56 | 0.0 | 6.3 | 0.0 | 14.3 | 24 |
| San Francisco | 2026-12-17 | 9.98 | 7.0 | 15.1 | 0.0 | 12.1 | 24 |
| Chicago | 2026-12-16 | -3.79 | -7.6 | 0.5 | 0.0 | 16.5 | 24 |
| New York | 2026-12-16 | 5.58 | 2.1 | 11.6 | 6.1 | 31.3 | 24 |
| Newark | 2026-12-16 | 5.6 | 2.0 | 11.6 | 8.0 | 28.8 | 24 |
| San Francisco | 2026-12-16 | 9.31 | 5.1 | 14.3 | 0.0 | 11.3 | 24 |
| Chicago | 2026-12-15 | -1.71 | -4.5 | 0.1 | 0.4 | 13.1 | 24 |
| New York | 2026-12-15 | 15.68 | 12.0 | 17.1 | 3.6 | 20.3 | 24 |

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 151 | 0.0 | 261.0 |
| New York | 0 | 17 | 0.0 | 12.7 |
| Newark | 0 | 21 | 0.0 | 27.6 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| San Francisco | 2026-11-11 | 16.03 | 2.35 |
| Newark | 2026-12-15 | 16.37 | 2.27 |
| Chicago | 2026-11-21 | 12.69 | 2.22 |
| San Francisco | 2026-11-12 | 15.78 | 2.21 |
| Chicago | 2026-12-16 | -3.79 | -2.2 |
| San Francisco | 2026-11-10 | 15.73 | 2.18 |
| Newark | 2026-11-23 | 15.54 | 2.01 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 165.1 | 16 |
| Newark | 146.5 | 10 |
| New York | 136.6 | 9 |
| Chicago | 72.0 | 11 |

## City leaders, 2026-12-21 (latest day complete in every city)

Model output, not station readings.

- Warmest high: Newark (12.5 C)
- Coldest low: Chicago (-1.0 C)
- Wettest: San Francisco (11.6 mm)
- Windiest: New York (29.9 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-22 15:05:37.495762 | 0.0 | 0 | 2026-12-22 23:00:00 |
| New York | 2026-12-22 15:05:37.495762 | 0.0 | 0 | 2026-12-22 23:00:00 |
| Newark | 2026-12-22 15:05:37.495762 | 0.0 | 0 | 2026-12-22 23:00:00 |
| San Francisco | 2026-12-22 15:05:37.495762 | 0.0 | 0 | 2026-12-22 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Streak at latest stored ended date (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 7 | 7 |
| New York | 5 | 12 |
| Newark | 5 | 12 |
| San Francisco | 0 | 16 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-16 | -3.79 | 43 |
| New York | 2026-12-15 | 15.68 | 2026-12-19 | 1.98 | 43 |
| Newark | 2026-12-15 | 16.37 | 2026-12-20 | 1.97 | 43 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-21 | 8.47 | 43 |

## Week over week temperature

Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. Cities with a missing date or temperature in those windows are omitted. Ended dates do not guarantee full hourly coverage. The minimum is the fewest stored hourly rows on any one date in either window. Two short windows of model output, not a climate trend.

| City | Latest local dates | Mean (C) | Previous local dates | Mean (C) | Change (C) | Min. hours on any date |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Chicago | 2026-12-15 to 2026-12-21 | -0.4 | 2026-12-08 to 2026-12-14 | 2.34 | -2.74 | 24 |
| New York | 2026-12-15 to 2026-12-21 | 5.63 | 2026-12-08 to 2026-12-14 | 7.57 | -1.94 | 24 |
| Newark | 2026-12-15 to 2026-12-21 | 5.74 | 2026-12-08 to 2026-12-14 | 6.92 | -1.18 | 24 |
| San Francisco | 2026-12-15 to 2026-12-21 | 9.75 | 2026-12-08 to 2026-12-14 | 9.22 | +0.53 | 24 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 43 | 584.4 | 0.0 |
| New York | 43 | 401.1 | 0.0 |
| Newark | 43 | 410.5 | 0.0 |
| San Francisco | 43 | 287.8 | 0.0 |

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
| Chicago | 42 | 2.03 | 7.83 | 2026-11-23 |
| New York | 42 | 2.74 | 10.1 | 2026-12-16 |
| Newark | 42 | 2.8 | 10.77 | 2026-12-16 |
| San Francisco | 42 | 0.78 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 43 | 21 | 48.8% | -7.6 | 2026-12-16 |
| New York | 43 | 4 | 9.3% | -1.5 | 2026-12-20 |
| Newark | 43 | 6 | 14.0% | -4.1 | 2026-12-20 |
| San Francisco | 43 | 0 | 0.0% | 5.0 | 2026-12-13 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 43 | 0.995 |
| Chicago | New York | 43 | 0.445 |
| Chicago | Newark | 43 | 0.421 |
| Chicago | San Francisco | 43 | 0.188 |
| Newark | San Francisco | 43 | 0.081 |
| New York | San Francisco | 43 | 0.058 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-21 | 43 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-21 | 43 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-21 | 43 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-21 | 43 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 43 | 7.6 | 13.5 | 2026-11-20 |
| New York | 43 | 8.2 | 14.0 | 2026-11-20 |
| Newark | 43 | 9.1 | 16.2 | 2026-11-18 |
| San Francisco | 43 | 7.0 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 43 | 9 | 20.9% | 36.7 | 2026-11-26 |
| New York | 43 | 9 | 20.9% | 42.0 | 2026-11-26 |
| Newark | 43 | 9 | 20.9% | 40.0 | 2026-11-26 |
| San Francisco | 43 | 1 | 2.3% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 43 | -0.169 | -7.1 |
| New York | 43 | -0.104 | -4.4 |
| Newark | 43 | -0.106 | -4.5 |
| San Francisco | 43 | -0.122 | -5.1 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 43 | 11 | 25.6% | 6.3 |
| New York | 43 | 9 | 20.9% | 15.0 |
| Newark | 43 | 10 | 23.3% | 14.7 |
| San Francisco | 43 | 16 | 37.2% | 10.3 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 43 | 19.6 | 29.0 |
| New York | 43 | 20.2 | 31.0 |
| Newark | 43 | 18.9 | 28.2 |
| San Francisco | 43 | 13.2 | 20.5 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| San Francisco | 2026-12-21 | 11.6 | 14.3 | heavy rain | complete |
| New York | 2026-12-14 | 30.4 | 40.8 | heavy rain | complete |
| Newark | 2026-12-14 | 25.3 | 25.6 | heavy rain | complete |
| Newark | 2026-12-07 | 17.0 | 34.7 | heavy rain | complete |
| Chicago | 2026-12-06 | 14.8 | 24.6 | heavy rain | complete |
| San Francisco | 2026-12-03 | 18.4 | 16.4 | heavy rain | complete |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
