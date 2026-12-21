# Weather Warehouse - daily dashboard

Generated 2026-12-21 20:06 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-21 | 2.46 | -1.0 | 6.6 | 0.0 | 22.7 | 24 |
| New York | 2026-12-21 | 6.75 | 3.1 | 11.9 | 0.0 | 29.9 | 24 |
| Newark | 2026-12-21 | 7.0 | 1.7 | 12.3 | 0.0 | 27.8 | 24 |
| San Francisco | 2026-12-21 | 8.07 | 5.5 | 11.0 | 11.6 | 21.1 | 24 |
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
| Newark | 2026-12-15 | 16.37 | 11.7 | 18.0 | 1.8 | 12.6 | 24 |
| San Francisco | 2026-12-15 | 10.15 | 7.4 | 14.9 | 0.0 | 10.9 | 24 |
| Chicago | 2026-12-14 | 0.19 | -1.0 | 1.6 | 8.0 | 23.2 | 24 |
| New York | 2026-12-14 | 13.59 | 9.0 | 17.0 | 30.4 | 40.8 | 24 |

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
| San Francisco | 2026-11-11 | 16.03 | 2.34 |
| Newark | 2026-12-15 | 16.37 | 2.24 |
| San Francisco | 2026-11-12 | 15.78 | 2.2 |
| Chicago | 2026-11-21 | 12.69 | 2.19 |
| Chicago | 2026-12-16 | -3.79 | -2.19 |
| San Francisco | 2026-11-10 | 15.73 | 2.17 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 165.1 | 16 |
| Newark | 146.5 | 10 |
| New York | 136.6 | 9 |
| Chicago | 71.2 | 11 |

## City leaders, 2026-12-20 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (15.1 C)
- Coldest low: Newark (-4.1 C)
- Wettest: San Francisco (7.2 mm)
- Windiest: San Francisco (24.6 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-21 15:05:52.809179 | 0.0 | 0 | 2026-12-21 23:00:00 |
| New York | 2026-12-21 15:05:52.809179 | 0.0 | 0 | 2026-12-21 23:00:00 |
| Newark | 2026-12-21 15:05:52.809179 | 0.0 | 0 | 2026-12-21 23:00:00 |
| San Francisco | 2026-12-21 15:05:52.809179 | 0.0 | 0 | 2026-12-21 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Streak at latest stored ended date (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 6 | 7 |
| New York | 4 | 12 |
| Newark | 4 | 12 |
| San Francisco | 0 | 16 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-16 | -3.79 | 42 |
| New York | 2026-12-15 | 15.68 | 2026-12-19 | 1.98 | 42 |
| Newark | 2026-12-15 | 16.37 | 2026-12-20 | 1.97 | 42 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-10 | 8.48 | 42 |

## Week over week temperature

Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. Cities with a gap in those windows are omitted. Ended dates do not guarantee full hourly coverage. Two short windows of model output, not a climate trend.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | -0.76 | 2.5 | -3.26 |
| New York | 6.49 | 7.6 | -1.11 |
| Newark | 6.4 | 6.97 | -0.57 |
| San Francisco | 9.97 | 9.11 | +0.86 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 42 | 569.1 | 0.0 |
| New York | 42 | 390.7 | 0.0 |
| Newark | 42 | 400.6 | 0.0 |
| San Francisco | 42 | 278.3 | 0.0 |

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
| Chicago | 41 | 2.08 | 7.83 | 2026-11-23 |
| New York | 41 | 2.68 | 10.1 | 2026-12-16 |
| Newark | 41 | 2.72 | 10.77 | 2026-12-16 |
| San Francisco | 41 | 0.76 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 42 | 20 | 47.6% | -7.6 | 2026-12-16 |
| New York | 42 | 4 | 9.5% | -1.5 | 2026-12-20 |
| Newark | 42 | 6 | 14.3% | -4.1 | 2026-12-20 |
| San Francisco | 42 | 0 | 0.0% | 5.0 | 2026-12-13 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 42 | 0.996 |
| Chicago | New York | 42 | 0.443 |
| Chicago | Newark | 42 | 0.42 |
| Chicago | San Francisco | 42 | 0.179 |
| Newark | San Francisco | 42 | 0.079 |
| New York | San Francisco | 42 | 0.05 |

## Data coverage

Completed city-local dates only, using model output. Missing dates are gaps between the first and last stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.

| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Chicago | 2026-11-09 | 2026-12-20 | 42 | 0 | 0 | 0 |
| New York | 2026-11-09 | 2026-12-20 | 42 | 0 | 0 | 0 |
| Newark | 2026-11-09 | 2026-12-20 | 42 | 0 | 0 | 0 |
| San Francisco | 2026-11-09 | 2026-12-20 | 42 | 0 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 42 | 7.6 | 13.5 | 2026-11-20 |
| New York | 42 | 8.2 | 14.0 | 2026-11-20 |
| Newark | 42 | 9.1 | 16.2 | 2026-11-18 |
| San Francisco | 42 | 7.0 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 42 | 9 | 21.4% | 36.7 | 2026-11-26 |
| New York | 42 | 8 | 19.1% | 42.0 | 2026-11-26 |
| Newark | 42 | 8 | 19.1% | 40.0 | 2026-11-26 |
| San Francisco | 42 | 1 | 2.4% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 42 | -0.175 | -7.2 |
| New York | 42 | -0.108 | -4.4 |
| Newark | 42 | -0.112 | -4.6 |
| San Francisco | 42 | -0.121 | -5.0 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 42 | 11 | 26.2% | 6.3 |
| New York | 42 | 9 | 21.4% | 15.0 |
| Newark | 42 | 10 | 23.8% | 14.7 |
| San Francisco | 42 | 15 | 35.7% | 10.2 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 42 | 19.5 | 29.0 |
| New York | 42 | 20.0 | 31.0 |
| Newark | 42 | 18.7 | 28.2 |
| San Francisco | 42 | 13.2 | 20.5 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| San Francisco | 2026-12-21 | 11.6 | 21.1 | heavy rain | in progress (includes forecast hours) |
| New York | 2026-12-14 | 30.4 | 40.8 | heavy rain | complete |
| Newark | 2026-12-14 | 25.3 | 25.6 | heavy rain | complete |
| Newark | 2026-12-07 | 17.0 | 34.7 | heavy rain | complete |
| Chicago | 2026-12-06 | 14.8 | 24.6 | heavy rain | complete |
| San Francisco | 2026-12-03 | 18.4 | 16.4 | heavy rain | complete |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
