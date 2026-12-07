# Source data

These are saved public FRED CSV snapshots used by the final website analysis, downloaded December 6, 2026. No API key or new download is needed to run the project. Keep these snapshots to reproduce the reported results; later FRED revisions may change them.

| File | Source and units | Frequency |
| --- | --- | --- |
| CPIAUCSL.csv | BLS CPI, seasonally adjusted, index 1982–84=100 | Monthly |
| FEDFUNDS.csv | Federal Reserve Board effective federal funds rate, percent, not seasonally adjusted | Monthly |
| MORTGAGE30US.csv | Freddie Mac 30-year fixed mortgage rate, percent, not seasonally adjusted | Weekly |
| HOUST.csv | Census Bureau/HUD total housing starts, thousands, seasonally adjusted annual rate | Monthly |

Official series: [CPI](https://fred.stlouisfed.org/series/CPIAUCSL), [policy rate](https://fred.stlouisfed.org/series/FEDFUNDS), [mortgage rate](https://fred.stlouisfed.org/series/MORTGAGE30US), [housing starts](https://fred.stlouisfed.org/series/HOUST).

Each CSV has an observation_date column and the named series. FRED also provides CSV downloads at `https://fred.stlouisfed.org/graph/fredgraph.csv?id=SERIES_ID`.

The saved files contain more history than the model uses. The script selects January 1990–September 2025 and averages weekly mortgage observations within each calendar month. It does not interpolate missing values. It stops if any selected monthly level is missing. Inflation is 100 times the monthly log difference of CPI; starts are 100 times log housing starts. Rates remain in percentage points. The resulting transformed sample is February 1990–September 2025 (428 months); two lags leave 426 estimation observations.

Source comparability limitations: Freddie Mac changed mortgage-rate methodology on November 17, 2022. Housing-starts coverage changed in September 1992 to include rebuilding on existing foundations. These changes occur within the study period and are not separately adjusted by this model. The snapshots include a missing October 2025 CPI value outside the selected period.
