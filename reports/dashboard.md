# Weather Warehouse - daily dashboard

Generated 2026-12-02 20:03 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-02 | 5.05 | 0.3 | 10.8 | 0.0 | 15.3 | 24 |
| New York | 2026-12-02 | 4.68 | 0.9 | 9.7 | 0.0 | 8.4 | 24 |
| Newark | 2026-12-02 | 4.6 | 0.3 | 10.3 | 0.0 | 7.5 | 24 |
| San Francisco | 2026-12-02 | 12.77 | 10.4 | 16.7 | 0.0 | 15.8 | 24 |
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

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 38 | 0.0 | 26.4 |
| New York | 0 | 3 | 0.0 | 0.2 |
| Newark | 0 | 3 | 0.0 | 0.8 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2.37 |
| Newark | 2026-11-23 | 15.54 | 2.2 |
| New York | 2026-11-25 | 3.47 | -2.08 |
| Newark | 2026-11-25 | 3.49 | -2.08 |
| New York | 2026-11-23 | 15.39 | 2.01 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 127.9 | 13 |
| Newark | 89.3 | 4 |
| New York | 78.1 | 4 |
| Chicago | 43.1 | 8 |

## City leaders, 2026-12-01 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (16.2 C)
- Coldest low: Chicago (-0.5 C)
- Wettest: San Francisco (1.4 mm)
- Windiest: New York (15.1 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-02 15:03:44.491871 | 0.0 | 0 | 2026-12-02 23:00:00 |
| New York | 2026-12-02 15:03:44.491871 | 0.0 | 0 | 2026-12-02 23:00:00 |
| Newark | 2026-12-02 15:03:44.491871 | 0.0 | 0 | 2026-12-02 23:00:00 |
| San Francisco | 2026-12-02 15:03:44.491871 | 0.0 | 0 | 2026-12-02 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 2 | 7 |
| New York | 1 | 12 |
| Newark | 1 | 12 |
| San Francisco | 0 | 4 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-11-30 | 1.19 | 23 |
| New York | 2026-11-23 | 15.39 | 2026-11-25 | 3.47 | 23 |
| Newark | 2026-11-23 | 15.54 | 2026-11-25 | 3.49 | 23 |
| San Francisco | 2026-11-11 | 16.03 | 2026-11-23 | 9.25 | 23 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 3.86 | 7.89 | -4.02 |
| New York | 7.75 | 11.95 | -4.20 |
| Newark | 7.64 | 11.75 | -4.11 |
| San Francisco | 13.25 | 10.43 | +2.82 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 23 | 283.4 | 0.0 |
| New York | 23 | 195.0 | 0.0 |
| Newark | 23 | 198.3 | 0.0 |
| San Francisco | 23 | 122.8 | 0.0 |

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
| Chicago | 22 | 1.91 | 7.83 | 2026-11-23 |
| New York | 22 | 2.35 | 8.59 | 2026-11-24 |
| Newark | 22 | 2.27 | 8.42 | 2026-11-24 |
| San Francisco | 22 | 0.9 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 23 | 7 | 30.4% | -1.8 | 2026-11-24 |
| New York | 23 | 1 | 4.3% | -0.1 | 2026-11-25 |
| Newark | 23 | 1 | 4.3% | -0.3 | 2026-11-25 |
| San Francisco | 23 | 0 | 0.0% | 5.5 | 2026-11-23 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 23 | 0.997 |
| Chicago | New York | 23 | 0.56 |
| Chicago | Newark | 23 | 0.525 |
| Newark | San Francisco | 23 | -0.196 |
| Chicago | San Francisco | 23 | -0.198 |
| New York | San Francisco | 23 | -0.2 |

## Data coverage

Completed days only. A short day has fewer than 24 hourly readings; any gaps would bias the daily statistics above.

| City | Days | Short days | Missing hours |
| --- | ---: | ---: | ---: |
| Chicago | 23 | 0 | 0 |
| New York | 23 | 0 | 0 |
| Newark | 23 | 0 | 0 |
| San Francisco | 23 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 23 | 8.5 | 13.5 | 2026-11-20 |
| New York | 23 | 8.4 | 14.0 | 2026-11-20 |
| Newark | 23 | 9.1 | 16.2 | 2026-11-18 |
| San Francisco | 23 | 6.3 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 23 | 6 | 26.1% | 36.7 | 2026-11-26 |
| New York | 23 | 5 | 21.7% | 42.0 | 2026-11-26 |
| Newark | 23 | 5 | 21.7% | 40.0 | 2026-11-26 |
| San Francisco | 23 | 1 | 4.3% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 23 | -0.154 | -3.4 |
| New York | 23 | -0.088 | -1.9 |
| Newark | 23 | -0.08 | -1.8 |
| San Francisco | 23 | -0.097 | -2.1 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 23 | 8 | 34.8% | 5.4 |
| New York | 23 | 4 | 17.4% | 19.4 |
| Newark | 23 | 4 | 17.4% | 22.3 |
| San Francisco | 23 | 13 | 56.5% | 9.8 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 23 | 19.8 | 29.4 |
| New York | 23 | 19.8 | 30.9 |
| Newark | 23 | 19.7 | 28.2 |
| San Francisco | 23 | 14.0 | 20.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |
| San Francisco | 2026-11-29 | 15.1 | 20.5 | heavy rain | complete |
| Chicago | 2026-11-26 | 12.7 | 36.7 | heavy rain | complete |
| New York | 2026-11-26 | 40.8 | 42.0 | heavy rain | complete |
| Newark | 2026-11-26 | 43.5 | 40.0 | heavy rain | complete |
| San Francisco | 2026-11-19 | 10.1 | 15.9 | heavy rain | complete |
| San Francisco | 2026-11-18 | 46.4 | 29.3 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
