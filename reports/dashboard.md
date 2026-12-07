# Weather Warehouse - daily dashboard

Generated 2026-12-07 15:03 UTC.

| city | day | avg_temp_c | min_temp_c | max_temp_c | total_precip_mm | max_wind_kmh | hours_observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chicago | 2026-12-07 | 1.23 | -0.2 | 3.6 | 0.0 | 28.7 | 24 |
| New York | 2026-12-07 | 11.64 | 3.1 | 18.7 | 9.7 | 30.6 | 24 |
| Newark | 2026-12-07 | 11.66 | 3.2 | 18.8 | 17.0 | 30.5 | 24 |
| San Francisco | 2026-12-07 | 9.15 | 5.7 | 13.4 | 0.0 | 9.8 | 24 |
| Chicago | 2026-12-06 | 7.65 | 3.5 | 9.2 | 14.8 | 24.6 | 24 |
| New York | 2026-12-06 | 8.39 | 5.2 | 11.7 | 0.7 | 22.1 | 24 |
| Newark | 2026-12-06 | 7.68 | 4.7 | 11.5 | 2.2 | 19.1 | 24 |
| San Francisco | 2026-12-06 | 9.02 | 5.9 | 12.0 | 0.0 | 15.9 | 24 |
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

## Heat / cold exposure (current window)

Hours at or above 30C / at or below 0C and degree-hours beyond each threshold. Illustrative thresholds, not clinical guidance.

| city | heat hours | cold hours | heat degree-hours | cold degree-hours |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 0 | 21 | 0.0 | 6.5 |
| New York | 0 | 0 | 0.0 | 0.0 |
| Newark | 0 | 0 | 0.0 | 0.0 |
| San Francisco | 0 | 0 | 0.0 | 0.0 |

## Unusual days

Completed days only: daily average temperature vs the city's other days (|z| >= 2). Informational: weather, not a data-quality failure.

| city | day | avg temp C | z-score |
| --- | --- | ---: | ---: |
| Newark | 2026-11-23 | 15.54 | 2.13 |
| Chicago | 2026-11-21 | 12.69 | 2.08 |
| New York | 2026-11-25 | 3.47 | -2.04 |
| Newark | 2026-11-25 | 3.49 | -2.0 |

## Precipitation

Model output in mm over the window; the current day includes forecast hours.

![Daily precipitation by city](precip_by_city.png)

| city | total mm | wet days (>=1 mm) |
| --- | ---: | ---: |
| San Francisco | 146.3 | 14 |
| Newark | 111.4 | 7 |
| New York | 96.5 | 6 |
| Chicago | 61.2 | 10 |

## City leaders, 2026-12-06 (latest day complete in every city)

Model output, not station readings.

- Warmest high: San Francisco (12.0 C)
- Coldest low: Chicago (3.5 C)
- Wettest: Chicago (14.8 mm)
- Windiest: Chicago (24.6 km/h)

## Source freshness

Last successful Open-Meteo fetch per city (empty or failed fetches do not count). The latest hour is normally ahead of now because the feed includes forecast hours.

| City | Last successful fetch | Age (h) | Failed fetches since | Latest hour held |
| --- | --- | ---: | ---: | --- |
| Chicago | 2026-12-07 10:03:40.526762 | 0.0 | 0 | 2026-12-07 23:00:00 |
| New York | 2026-12-07 10:03:40.526762 | 0.0 | 0 | 2026-12-07 23:00:00 |
| Newark | 2026-12-07 10:03:40.526762 | 0.0 | 0 | 2026-12-07 23:00:00 |
| San Francisco | 2026-12-07 10:03:40.526762 | 0.0 | 0 | 2026-12-07 23:00:00 |

## Dry-day streaks (rain under 1 mm)

Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.

| City | Current streak (days) | Longest streak (days) |
| --- | ---: | ---: |
| Chicago | 0 | 7 |
| New York | 1 | 12 |
| Newark | 0 | 12 |
| San Francisco | 3 | 4 |

## Warmest and coldest completed days

By daily average temperature, within the current data window only. Model output, not climate records.

| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |
| --- | --- | ---: | --- | ---: | ---: |
| Chicago | 2026-11-21 | 12.69 | 2026-11-30 | 1.19 | 28 |
| New York | 2026-11-23 | 15.39 | 2026-11-25 | 3.47 | 28 |
| Newark | 2026-11-23 | 15.54 | 2026-11-25 | 3.49 | 28 |
| San Francisco | 2026-11-11 | 16.03 | 2026-12-06 | 9.02 | 28 |

## Week over week temperature

Mean daily average temperature, latest 7 completed days vs the 7 before. Two short windows, model output.

| City | Latest 7 days (C) | Previous 7 days (C) | Change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 6.82 | 3.73 | +3.09 |
| New York | 9.22 | 8.52 | +0.70 |
| Newark | 8.99 | 8.47 | +0.52 |
| San Francisco | 11.46 | 12.33 | -0.88 |

## Degree days (base 18 C)

Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. Illustrative base, model output, current window only.

| City | Days | Heating degree days | Cooling degree days |
| --- | ---: | ---: | ---: |
| Chicago | 28 | 329.3 | 0.0 |
| New York | 28 | 237.3 | 0.0 |
| Newark | 28 | 242.2 | 0.0 |
| San Francisco | 28 | 159.9 | 0.0 |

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
| Chicago | 27 | 1.98 | 7.83 | 2026-11-23 |
| New York | 27 | 2.54 | 8.59 | 2026-11-24 |
| Newark | 27 | 2.51 | 8.42 | 2026-11-24 |
| San Francisco | 27 | 0.9 | 2.27 | 2026-11-24 |

## Frost days (minimum at or below 0 C)

Completed days only. Model output, current window only.

| City | Days | Frost days | Share | Coldest minimum (C) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 28 | 7 | 25.0% | -1.8 | 2026-11-24 |
| New York | 28 | 1 | 3.6% | -0.1 | 2026-11-25 |
| Newark | 28 | 1 | 3.6% | -0.3 | 2026-11-25 |
| San Francisco | 28 | 0 | 0.0% | 5.5 | 2026-11-23 |

## City temperature co-movement

Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.

| City A | City B | Shared days | r |
| --- | --- | ---: | ---: |
| New York | Newark | 28 | 0.996 |
| Chicago | New York | 28 | 0.543 |
| Chicago | Newark | 28 | 0.504 |
| Newark | San Francisco | 28 | -0.224 |
| New York | San Francisco | 28 | -0.24 |
| Chicago | San Francisco | 28 | -0.335 |

## Data coverage

Completed days only. A short day has fewer than 24 hourly readings; any gaps would bias the daily statistics above.

| City | Days | Short days | Missing hours |
| --- | ---: | ---: | ---: |
| Chicago | 28 | 0 | 0 |
| New York | 28 | 0 | 0 |
| Newark | 28 | 0 | 0 |
| San Francisco | 28 | 0 | 0 |

## Daily temperature range

Maximum minus minimum temperature per completed day. Model output, current window only.

| City | Days | Mean range (C) | Widest (C) | On |
| --- | ---: | ---: | ---: | --- |
| Chicago | 28 | 8.1 | 13.5 | 2026-11-20 |
| New York | 28 | 8.4 | 14.0 | 2026-11-20 |
| Newark | 28 | 9.2 | 16.2 | 2026-11-18 |
| San Francisco | 28 | 6.4 | 12.3 | 2026-11-10 |

## Breezy days (peak wind at or above 25 km/h)

Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.

| City | Days | Breezy days | Share | Peak (km/h) | On |
| --- | ---: | ---: | ---: | ---: | --- |
| Chicago | 28 | 6 | 21.4% | 36.7 | 2026-11-26 |
| New York | 28 | 5 | 17.9% | 42.0 | 2026-11-26 |
| Newark | 28 | 5 | 17.9% | 40.0 | 2026-11-26 |
| San Francisco | 28 | 1 | 3.6% | 29.3 | 2026-11-18 |

## Temperature drift over the window

Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.

| City | Days | Slope (C/day) | Fitted change (C) |
| --- | ---: | ---: | ---: |
| Chicago | 28 | 0.017 | 0.5 |
| New York | 28 | -0.041 | -1.1 |
| Newark | 28 | -0.043 | -1.2 |
| San Francisco | 28 | -0.124 | -3.3 |

## Wet-day frequency and intensity

Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.

| City | Days | Wet days | Share | Mean rain on wet days (mm) |
| --- | ---: | ---: | ---: | ---: |
| Chicago | 28 | 10 | 35.7% | 6.1 |
| New York | 28 | 5 | 17.9% | 17.1 |
| Newark | 28 | 6 | 21.4% | 15.7 |
| San Francisco | 28 | 14 | 50.0% | 10.4 |

## Daily peak wind summary

Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.

| City | Days | Mean peak (km/h) | 90th percentile (km/h) |
| --- | ---: | ---: | ---: |
| Chicago | 28 | 19.4 | 29.4 |
| New York | 28 | 19.1 | 30.9 |
| Newark | 28 | 18.8 | 28.2 |
| San Francisco | 28 | 13.8 | 20.9 |

![Total rain per city](rain_totals.png)


![Daily temperature range by city](temp_range_by_city.png)


## Severe-weather days

![Daily peak wind by city](wind_by_city.png)

Daily rain >= 10 mm or wind >= 50 km/h. Illustrative thresholds, not official weather alerts. Values are Open-Meteo model output in mm and km/h per city-local day, not gauge observations; a day still in progress includes forecast hours.

| city | day | precip mm | max wind km/h | why | day status |
| --- | --- | ---: | ---: | --- | --- |
| Newark | 2026-12-07 | 17.0 | 30.5 | heavy rain | in progress (includes forecast hours) |
| Chicago | 2026-12-06 | 14.8 | 24.6 | heavy rain | complete |
| San Francisco | 2026-12-03 | 18.4 | 16.4 | heavy rain | complete |
| New York | 2026-11-30 | 11.6 | 30.9 | heavy rain | complete |
| Newark | 2026-11-30 | 11.1 | 27.9 | heavy rain | complete |
| San Francisco | 2026-11-29 | 15.1 | 20.5 | heavy rain | complete |
| Chicago | 2026-11-26 | 12.7 | 36.7 | heavy rain | complete |
| New York | 2026-11-26 | 40.8 | 42.0 | heavy rain | complete |

![Average temperature by city](avg_temp_by_city.png)

Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API (past days are model `past_days` output, not observations).
