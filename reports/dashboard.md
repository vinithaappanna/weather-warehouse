# Weather Warehouse - daily dashboard

Generated 2026-12-06 15:04 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-06 | 7.97 | 2.8 | 9.8 | 18.7 | 28.0 | 24 |
| New York | 2026-12-06 | 7.92 | 5.2 | 11.4 | 0.8 | 25.2 | 24 |
| Newark | 2026-12-06 | 7.28 | 4.7 | 10.2 | 1.1 | 19.1 | 24 |
| San Francisco | 2026-12-06 | 8.71 | 6.7 | 11.2 | 0.0 | 15.6 | 24 |
| Chicago | 2026-12-05 | 10.38 | 9.1 | 12.4 | 0.0 | 15.3 | 24 |
| New York | 2026-12-05 | 14.7 | 12.1 | 19.7 | 7.6 | 18.3 | 24 |
| Newark | 2026-12-05 | 14.54 | 11.2 | 19.6 | 2.9 | 17.9 | 24 |
| San Francisco | 2026-12-05 | 9.72 | 6.3 | 14.6 | 0.0 | 6.6 | 24 |
| Chicago | 2026-12-04 | 10.77 | 8.4 | 12.5 | 3.3 | 22.7 | 24 |
| New York | 2026-12-04 | 11.34 | 6.7 | 15.5 | 0.4 | 15.8 | 24 |
| Newark | 2026-12-04 | 11.35 | 6.3 | 15.9 | 0.0 | 16.0 | 24 |
| San Francisco | 2026-12-04 | 10.14 | 7.7 | 14.7 | 0.0 | 15.9 | 24 |
| Chicago | 2026-12-03 | 9.94 | 7.1 | 13.6 | 0.0 | 13.0 | 24 |
| New York | 2026-12-03 | 8.18 | 3.6 | 13.8 | 0.0 | 15.1 | 24 |
| Newark | 2026-12-03 | 7.53 | 1.2 | 14.7 | 0.0 | 13.7 | 24 |
| San Francisco | 2026-12-03 | 11.09 | 9.1 | 14.0 | 18.4 | 16.4 | 24 |
| Chicago | 2026-12-02 | 5.42 | 0.3 | 11.7 | 0.0 | 11.8 | 24 |
| New York | 2026-12-02 | 5.1 | 0.9 | 10.0 | 0.0 | 8.0 | 24 |
| Newark | 2026-12-02 | 4.98 | 0.3 | 10.6 | 0.0 | 7.7 | 24 |
| San Francisco | 2026-12-02 | 12.99 | 10.4 | 17.2 | 0.0 | 10.3 | 24 |
| Chicago | 2026-12-01 | 2.39 | -0.5 | 6.6 | 0.0 | 15.0 | 24 |
| New York | 2026-12-01 | 6.04 | 3.3 | 9.8 | 0.0 | 15.1 | 24 |
| Newark | 2026-12-01 | 6.2 | 3.4 | 10.2 | 0.0 | 14.7 | 24 |
| San Francisco | 2026-12-01 | 13.45 | 11.8 | 16.2 | 1.4 | 12.4 | 24 |
| Chicago | 2026-11-30 | 1.19 | -0.5 | 4.2 | 0.0 | 14.5 | 24 |
| New York | 2026-11-30 | 10.78 | 5.6 | 14.2 | 11.6 | 30.9 | 24 |
| Newark | 2026-11-30 | 10.67 | 6.1 | 13.8 | 11.1 | 27.9 | 24 |
| San Francisco | 2026-11-30 | 13.78 | 12.4 | 15.7 | 7.3 | 13.0 | 24 |
| Chicago | 2026-11-29 | 5.37 | 0.8 | 7.4 | 2.2 | 23.4 | 24 |
| New York | 2026-11-29 | 8.81 | 4.3 | 13.0 | 0.0 | 15.4 | 24 |

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 19 | 0.0 | 6.1 |
| New York | 0 | 0 | 0.0 | 0.0 |
| Newark | 0 | 0 | 0.0 | 0.0 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Newark | 2026-11-23 | 15.54 | 2.08 |
| Chicago | 2026-11-21 | 12.69 | 2.07 |
| New York | 2026-11-25 | 3.47 | -2.02 |
| Newark | 2026-11-25 | 3.49 | -2.0 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 146.3 | 14 |
| Newark | 93.3 | 6 |
| New York | 86.9 | 5 |
| Chicago | 65.1 | 10 |

## City leaders, 2026-12-05 (latest day complete in every city)

Model output, not station readings.

- Warmest high: New York (19.7 C)
- Coldest low: San Francisco (6.3 C)
- Wettest: New York (7.6 mm)
- Windiest: New York (18.3 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-06 10:04:18.363978 | 0.0 | 0 | 2026-12-06 23:00:00 |
| New York | 2026-12-06 10:04:18.363978 | 0.0 | 0 | 2026-12-06 23:00:00 |
| Newark | 2026-12-06 10:04:18.363978 | 0.0 | 0 | 2026-12-06 23:00:00 |
| San Francisco | 2026-12-06 10:04:18.363978 | 0.0 | 0 | 2026-12-06 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 1 | 7 |
| New York | 0 | 12 |
| Newark | 0 | 12 |
| San Francisco | 2 | 4 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-11-30 | 1.19 | 27 |
| New York | 2026-11-23 | 15.39 | 2026-11-25 | 3.47 | 27 |
| Newark | 2026-11-23 | 15.54 | 2026-11-25 | 3.49 | 27 |
| San Francisco | 2026-11-11 | 16.03 | 2026-11-23 | 9.25 | 27 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 6.49 | 4.27 | +2.22 |
| New York | 9.28 | 9.22 | +0.06 |
| Newark | 9.19 | 9.09 | +0.11 |
| San Francisco | 12.28 | 11.67 | +0.61 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 27 | 318.9 | 0.0 |
| New York | 27 | 227.7 | 0.0 |
| Newark | 27 | 231.9 | 0.0 |
| San Francisco | 27 | 150.9 | 0.0 |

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
| Chicago | 26 | 1.95 | 7.83 | 2026-11-23 |
| New York | 26 | 2.4 | 8.59 | 2026-11-24 |
| Newark | 26 | 2.34 | 8.42 | 2026-11-24 |
| San Francisco | 26 | 0.91 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 27 | 7 | 25.9% | -1.8 | 2026-11-24 |
| New York | 27 | 1 | 3.7% | -0.1 | 2026-11-25 |
| Newark | 27 | 1 | 3.7% | -0.3 | 2026-11-25 |
| San Francisco | 27 | 0 | 0.0% | 5.5 | 2026-11-23 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 27 | 0.997 |
| Chicago | New York | 27 | 0.552 |
| Chicago | Newark | 27 | 0.517 |
| Newark | San Francisco | 27 | -0.269 |
| New York | San Francisco | 27 | -0.274 |
| Chicago | San Francisco | 27 | -0.327 |

## Data coverage

Completed days only. A short day has fewer than 24 hourly readings; any gaps would bias the daily statistics above.

| City | Days | Short days | Missing hours |
| --- | ---: | ---: | ---: |
| Chicago | 27 | 0 | 0 |
| New York | 27 | 0 | 0 |
| Newark | 27 | 0 | 0 |
| San Francisco | 27 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 27 | 8.2 | 13.5 | 2026-11-20 |
| New York | 27 | 8.4 | 14.0 | 2026-11-20 |
| Newark | 27 | 9.3 | 16.2 | 2026-11-18 |
| San Francisco | 27 | 6.4 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 27 | 6 | 22.2% | 36.7 | 2026-11-26 |
| New York | 27 | 5 | 18.5% | 42.0 | 2026-11-26 |
| Newark | 27 | 5 | 18.5% | 40.0 | 2026-11-26 |
| San Francisco | 27 | 1 | 3.7% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 27 | 0.007 | 0.2 |
| New York | 27 | -0.036 | -0.9 |
| Newark | 27 | -0.034 | -0.9 |
| San Francisco | 27 | -0.11 | -2.9 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 27 | 9 | 33.3% | 5.2 |
| New York | 27 | 5 | 18.5% | 17.1 |
| Newark | 27 | 5 | 18.5% | 18.4 |
| San Francisco | 27 | 14 | 51.8% | 10.4 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 27 | 19.2 | 29.4 |
| New York | 27 | 19.0 | 30.9 |
| Newark | 27 | 18.8 | 28.2 |
| San Francisco | 27 | 13.7 | 20.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| Chicago | 2026-12-06 | 18.7 | 28.0 | heavy rain | in progress (includes forecast hours) |
| San Francisco | 2026-12-03 | 18.4 | 16.4 | heavy rain | complete |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |
| San Francisco | 2026-11-29 | 15.1 | 20.5 | heavy rain | complete |
| Chicago | 2026-11-26 | 12.7 | 36.7 | heavy rain | complete |
| New York | 2026-11-26 | 40.8 | 42.0 | heavy rain | complete |
| Newark | 2026-11-26 | 43.5 | 40.0 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
