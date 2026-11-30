# Weather Warehouse - daily dashboard

Generated 2026-11-30 15:05 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-11-30 | 1.28 | -0.4 | 3.2 | 0.0 | 14.5 | 24 |
| New York | 2026-11-30 | 9.65 | 3.2 | 13.7 | 11.6 | 25.8 | 24 |
| Newark | 2026-11-30 | 9.39 | 3.0 | 14.0 | 11.1 | 24.0 | 24 |
| San Francisco | 2026-11-30 | 13.47 | 11.8 | 15.7 | 1.1 | 15.8 | 24 |
| Chicago | 2026-11-29 | 5.37 | 0.8 | 7.4 | 2.2 | 23.4 | 24 |
| New York | 2026-11-29 | 8.81 | 4.3 | 13.0 | 0.0 | 15.4 | 24 |
| Newark | 2026-11-29 | 9.09 | 4.3 | 14.6 | 0.0 | 13.7 | 24 |
| San Francisco | 2026-11-29 | 14.79 | 11.5 | 17.8 | 15.1 | 20.5 | 24 |
| Chicago | 2026-11-28 | 4.95 | 0.7 | 10.8 | 0.0 | 18.3 | 24 |
| New York | 2026-11-28 | 7.59 | 5.4 | 10.4 | 0.0 | 31.0 | 24 |
| Newark | 2026-11-28 | 7.59 | 5.0 | 10.9 | 0.0 | 28.2 | 24 |
| San Francisco | 2026-11-28 | 12.87 | 10.6 | 16.5 | 0.0 | 12.1 | 24 |
| Chicago | 2026-11-27 | 4.21 | 1.8 | 6.8 | 9.7 | 36.7 | 24 |
| New York | 2026-11-27 | 10.55 | 6.4 | 13.9 | 0.4 | 26.8 | 24 |
| Newark | 2026-11-27 | 10.16 | 6.4 | 12.6 | 0.0 | 21.7 | 24 |
| San Francisco | 2026-11-27 | 12.19 | 9.2 | 15.9 | 0.0 | 11.9 | 24 |
| Chicago | 2026-11-26 | 5.6 | 4.1 | 6.6 | 12.7 | 36.7 | 24 |
| New York | 2026-11-26 | 7.02 | 5.6 | 10.9 | 40.8 | 42.0 | 24 |
| Newark | 2026-11-26 | 6.31 | 4.6 | 10.8 | 43.5 | 40.0 | 24 |
| San Francisco | 2026-11-26 | 12.55 | 10.1 | 16.4 | 0.0 | 10.4 | 24 |
| Chicago | 2026-11-25 | 3.34 | 0.7 | 5.4 | 0.0 | 29.0 | 24 |
| New York | 2026-11-25 | 3.47 | -0.1 | 5.9 | 0.0 | 18.1 | 24 |
| Newark | 2026-11-25 | 3.49 | -0.3 | 6.9 | 0.0 | 19.4 | 24 |
| San Francisco | 2026-11-25 | 13.15 | 10.6 | 15.9 | 3.3 | 11.4 | 24 |
| Chicago | 2026-11-24 | 1.35 | -1.8 | 4.5 | 0.0 | 18.8 | 24 |
| New York | 2026-11-24 | 6.8 | 2.1 | 10.0 | 0.0 | 23.5 | 24 |
| Newark | 2026-11-24 | 7.12 | 2.6 | 10.1 | 0.0 | 24.6 | 24 |
| San Francisco | 2026-11-24 | 11.52 | 7.9 | 14.9 | 5.0 | 10.4 | 24 |
| Chicago | 2026-11-23 | 1.32 | -1.1 | 5.5 | 0.0 | 16.6 | 24 |
| New York | 2026-11-23 | 15.39 | 10.2 | 20.9 | 0.0 | 20.6 | 24 |

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 27 | 0.0 | 22.1 |
| New York | 0 | 3 | 0.0 | 0.2 |
| Newark | 0 | 3 | 0.0 | 0.8 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2.31 |
| Newark | 2026-11-23 | 15.54 | 2.14 |
| New York | 2026-11-25 | 3.47 | -2.11 |
| Newark | 2026-11-25 | 3.49 | -2.1 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 120.3 | 12 |
| Newark | 89.3 | 4 |
| New York | 78.1 | 4 |
| Chicago | 43.1 | 8 |

## City leaders, 2026-11-29 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (17.8 C)
- Coldest low: Chicago (0.8 C)
- Wettest: San Francisco (15.1 mm)
- Windiest: Chicago (23.4 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-11-30 10:05:24.232536 | 0.0 | 0 | 2026-11-30 23:00:00 |
| New York | 2026-11-30 10:05:24.232536 | 0.0 | 0 | 2026-11-30 23:00:00 |
| Newark | 2026-11-30 10:05:24.232536 | 0.0 | 0 | 2026-11-30 23:00:00 |
| San Francisco | 2026-11-30 10:05:24.232536 | 0.0 | 0 | 2026-11-30 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 0 | 7 |
| New York | 3 | 12 |
| Newark | 3 | 12 |
| San Francisco | 0 | 4 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-11-23 | 1.32 | 21 |
| New York | 2026-11-23 | 15.39 | 2026-11-25 | 3.47 | 21 |
| Newark | 2026-11-23 | 15.54 | 2026-11-25 | 3.49 | 21 |
| San Francisco | 2026-11-11 | 16.03 | 2026-11-23 | 9.25 | 21 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 3.73 | 8.9 | -5.17 |
| New York | 8.52 | 11.02 | -2.50 |
| Newark | 8.47 | 10.75 | -2.28 |
| San Francisco | 12.33 | 10.66 | +1.67 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 21 | 251.0 | 0.0 |
| New York | 21 | 175.8 | 0.0 |
| Newark | 21 | 179.1 | 0.0 |
| San Francisco | 21 | 114.1 | 0.0 |

## Wettest completed days

Model output, current window only.

| City | Day | Precip (mm) |
| --- | --- | ---: |
| San Francisco | 2026-11-18 | 46.4 |
| Newark | 2026-11-26 | 43.5 |
| New York | 2026-11-26 | 40.8 |
| Newark | 2026-11-12 | 31.3 |
| New York | 2026-11-12 | 21.7 |

## Windiest completed days

Maximum hourly wind speed. Model output, current window only.

| City | Day | Max wind (km/h) |
| --- | --- | ---: |
| New York | 2026-11-26 | 42.0 |
| Newark | 2026-11-26 | 40.0 |
| Chicago | 2026-11-27 | 36.7 |
| Chicago | 2026-11-26 | 36.7 |
| New York | 2026-11-28 | 31.0 |

## Day-to-day temperature volatility

Mean absolute change in daily average temperature between consecutive completed days. Model output, current window only.

| City | Day pairs | Mean change (C) | Largest swing (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 20 | 1.83 | 7.83 | 2026-11-23 |
| New York | 20 | 2.25 | 8.59 | 2026-11-24 |
| Newark | 20 | 2.2 | 8.42 | 2026-11-24 |
| San Francisco | 20 | 0.93 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 21 | 5 | 23.8% | -1.8 | 2026-11-24 |
| New York | 21 | 1 | 4.8% | -0.1 | 2026-11-25 |
| Newark | 21 | 1 | 4.8% | -0.3 | 2026-11-25 |
| San Francisco | 21 | 0 | 0.0% | 5.5 | 2026-11-23 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 21 | 0.997 |
| Chicago | New York | 21 | 0.589 |
| Chicago | Newark | 21 | 0.553 |
| Chicago | San Francisco | 21 | -0.157 |
| Newark | San Francisco | 21 | -0.195 |
| New York | San Francisco | 21 | -0.198 |

## Data coverage

Completed days only. A short day has fewer than 24 hourly readings; any gaps would bias the daily statistics above.

| City | Days | Short days | Missing hours |
| --- | ---: | ---: | ---: |
| Chicago | 21 | 0 | 0 |
| New York | 21 | 0 | 0 |
| Newark | 21 | 0 | 0 |
| San Francisco | 21 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 21 | 8.7 | 13.5 | 2026-11-20 |
| New York | 21 | 8.4 | 14.0 | 2026-11-20 |
| Newark | 21 | 9.3 | 16.2 | 2026-11-18 |
| San Francisco | 21 | 6.6 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 21 | 6 | 28.6% | 36.7 | 2026-11-26 |
| New York | 21 | 4 | 19.1% | 42.0 | 2026-11-26 |
| Newark | 21 | 4 | 19.1% | 40.0 | 2026-11-26 |
| San Francisco | 21 | 1 | 4.8% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 21 | -0.087 | -1.7 |
| New York | 21 | -0.079 | -1.6 |
| Newark | 21 | -0.075 | -1.5 |
| San Francisco | 21 | -0.156 | -3.1 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 21 | 8 | 38.1% | 5.4 |
| New York | 21 | 3 | 14.3% | 22.0 |
| Newark | 21 | 3 | 14.3% | 26.1 |
| San Francisco | 21 | 11 | 52.4% | 10.8 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 21 | 20.3 | 29.4 |
| New York | 21 | 19.5 | 29.9 |
| Newark | 21 | 19.5 | 28.2 |
| San Francisco | 21 | 14.1 | 20.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| New York | 2026-11-30 | 11.6 | 25.8 | heavy rain | in progress (includes forecast hours) |
| Newark | 2026-11-30 | 11.1 | 24.0 | heavy rain | in progress (includes forecast hours) |
| San Francisco | 2026-11-29 | 15.1 | 20.5 | heavy rain | complete |
| Chicago | 2026-11-26 | 12.7 | 36.7 | heavy rain | complete |
| New York | 2026-11-26 | 40.8 | 42.0 | heavy rain | complete |
| Newark | 2026-11-26 | 43.5 | 40.0 | heavy rain | complete |
| San Francisco | 2026-11-19 | 10.1 | 15.9 | heavy rain | complete |
| San Francisco | 2026-11-18 | 46.4 | 29.3 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
