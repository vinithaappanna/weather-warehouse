# Weather Warehouse - daily dashboard

Generated 2026-12-16 15:05 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-16 | -4.53 | -7.6 | -0.6 | 0.0 | 15.6 | 24 |
| New York | 2026-12-16 | 5.17 | 0.5 | 11.6 | 3.7 | 29.2 | 24 |
| Newark | 2026-12-16 | 5.07 | 0.3 | 11.6 | 8.7 | 24.6 | 24 |
| San Francisco | 2026-12-16 | 9.67 | 5.4 | 15.3 | 0.0 | 11.2 | 24 |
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
| Newark | 2026-12-10 | 6.1 | 1.6 | 10.5 | 0.0 | 10.2 | 24 |
| San Francisco | 2026-12-10 | 8.48 | 6.4 | 10.5 | 0.0 | 13.0 | 24 |
| Chicago | 2026-12-09 | 1.99 | -1.2 | 7.1 | 0.0 | 14.8 | 24 |
| New York | 2026-12-09 | 5.69 | 1.4 | 11.3 | 0.0 | 13.7 | 24 |

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 92 | 0.0 | 172.9 |
| New York | 0 | 0 | 0.0 | 0.0 |
| Newark | 0 | 2 | 0.0 | 0.1 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Newark | 2026-12-15 | 16.37 | 2.28 |
| Chicago | 2026-11-21 | 12.69 | 2.21 |
| San Francisco | 2026-11-11 | 16.03 | 2.18 |
| San Francisco | 2026-11-12 | 15.78 | 2.04 |
| San Francisco | 2026-11-10 | 15.73 | 2.01 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| Newark | 147.2 | 10 |
| San Francisco | 146.3 | 14 |
| New York | 134.2 | 9 |
| Chicago | 70.4 | 11 |

## City leaders, 2026-12-15 (latest day complete in every city)

Model output, not station readings.

- Warmest high: Newark (18.0 C)
- Coldest low: Chicago (-4.5 C)
- Wettest: New York (3.6 mm)
- Windiest: New York (20.3 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-16 10:05:06.897902 | 0.0 | 0 | 2026-12-16 23:00:00 |
| New York | 2026-12-16 10:05:06.897902 | 0.0 | 0 | 2026-12-16 23:00:00 |
| Newark | 2026-12-16 10:05:06.897902 | 0.0 | 0 | 2026-12-16 23:00:00 |
| San Francisco | 2026-12-16 10:05:06.897902 | 0.0 | 0 | 2026-12-16 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 1 | 7 |
| New York | 0 | 12 |
| Newark | 0 | 12 |
| San Francisco | 12 | 12 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-12-15 | -1.71 | 37 |
| New York | 2026-12-15 | 15.68 | 2026-11-25 | 3.47 | 37 |
| Newark | 2026-12-15 | 16.37 | 2026-11-25 | 3.49 | 37 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-10 | 8.48 | 37 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 1.81 | 6.77 | -4.96 |
| New York | 8.95 | 9.64 | -0.69 |
| Newark | 8.51 | 9.2 | -0.69 |
| San Francisco | 9.33 | 10.23 | -0.89 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 37 | 475.3 | 0.0 |
| New York | 37 | 316.8 | 0.0 |
| Newark | 37 | 326.3 | 0.0 |
| San Francisco | 37 | 237.9 | 0.0 |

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
| Chicago | 36 | 2.09 | 7.83 | 2026-11-23 |
| New York | 36 | 2.62 | 8.59 | 2026-11-24 |
| Newark | 36 | 2.65 | 8.42 | 2026-11-24 |
| San Francisco | 36 | 0.8 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 37 | 15 | 40.5% | -4.5 | 2026-12-15 |
| New York | 37 | 1 | 2.7% | -0.1 | 2026-11-25 |
| Newark | 37 | 2 | 5.4% | -0.3 | 2026-11-25 |
| San Francisco | 37 | 0 | 0.0% | 5.0 | 2026-12-13 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 37 | 0.994 |
| Chicago | New York | 37 | 0.282 |
| Chicago | Newark | 37 | 0.263 |
| Chicago | San Francisco | 37 | 0.062 |
| Newark | San Francisco | 37 | -0.052 |
| New York | San Francisco | 37 | -0.093 |

## Data coverage

Completed days only. A short day has fewer than 24 hourly readings; any gaps would bias the daily statistics above.

| City | Days | Short days | Missing hours |
| --- | ---: | ---: | ---: |
| Chicago | 37 | 0 | 0 |
| New York | 37 | 0 | 0 |
| Newark | 37 | 0 | 0 |
| San Francisco | 37 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 37 | 7.7 | 13.5 | 2026-11-20 |
| New York | 37 | 8.3 | 14.0 | 2026-11-20 |
| Newark | 37 | 9.2 | 16.2 | 2026-11-18 |
| San Francisco | 37 | 6.8 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 37 | 8 | 21.6% | 36.7 | 2026-11-26 |
| New York | 37 | 7 | 18.9% | 42.0 | 2026-11-26 |
| Newark | 37 | 7 | 18.9% | 40.0 | 2026-11-26 |
| San Francisco | 37 | 1 | 2.7% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 37 | -0.129 | -4.7 |
| New York | 37 | -0.021 | -0.7 |
| Newark | 37 | -0.03 | -1.1 |
| San Francisco | 37 | -0.141 | -5.1 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 37 | 11 | 29.7% | 6.3 |
| New York | 37 | 8 | 21.6% | 16.1 |
| Newark | 37 | 9 | 24.3% | 15.4 |
| San Francisco | 37 | 14 | 37.8% | 10.4 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 37 | 19.8 | 29.4 |
| New York | 37 | 20.0 | 31.0 |
| Newark | 37 | 18.8 | 28.2 |
| San Francisco | 37 | 13.1 | 20.5 |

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
