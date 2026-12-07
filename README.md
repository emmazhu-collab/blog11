# Blog 11: How Do Monetary Policy Shocks Affect the U.S. Housing Market?

This project reproduces the Bayesian structural vector autoregression (SVAR) analysis used in Blog 11. Python handles data preparation, model estimation, and impulse responses. R computes the MCMC convergence diagnostics.

The repository contains public data, analysis code, posterior summaries, diagnostics, and figures. It runs independently of the blog website.

## Project Structure

```text
blog11/
├── .gitignore
├── blog11.Rproj
├── README.md
├── requirements.txt
├── code/
│   ├── run_all.py
│   ├── analysis.py
│   └── diagnostics.R
├── data/
│   ├── README.md
│   ├── CPIAUCSL.csv
│   ├── FEDFUNDS.csv
│   ├── MORTGAGE30US.csv
│   └── HOUST.csv
└── results/
    ├── monthly_transformed.csv
    ├── irf_summary.csv
    ├── irf_summary_stable.csv
    ├── diagnostic_chains.csv
    ├── diagnostics.csv
    ├── analysis_summary.json
    ├── impulse-responses.png
    ├── trace.png
    ├── python_environment.json
    └── R_session_info.txt
```

## How to Reproduce the Analysis

The saved run was verified with Python 3.13.9 and R with the `coda` package. Install Python and R before starting. The commands below use macOS/Linux paths. Run these commands in a terminal from the `blog11` project root, where `requirements.txt` is located. If using RStudio, open `blog11.Rproj` and select the **Terminal** tab instead of the R Console. RStudio is optional; the main analysis runs in Python.

### Step 1: Install Python dependencies

Run these commands once to create a project-specific Python environment and install the packages:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### Step 2: Install the required R package

Rscript must be available on PATH. Install `coda` once:

```bash
Rscript -e 'install.packages("coda", repos="https://cloud.r-project.org")'
```

### Step 3: Run the full analysis

After setup, this single command runs the complete workflow:

```bash
.venv/bin/python code/run_all.py
```

The runner checks dependencies, executes `analysis.py` in Python, then runs `diagnostics.R` in R. All generated outputs are saved in `results/`. There is no need to run the two scripts separately. Successful completion prints `Complete. Results saved in` followed by the results directory.

No FRED API key, network connection, website directory, or Quarto is needed after installation. A run replaces generated files in `results/` but never edits the source CSVs. The environment records describe the versions used for the saved run; tiny floating-point differences can occur on other systems.

## Data and Sources

| Model variable | FRED series | Original frequency | Transformation |
| --- | --- | --- | --- |
| Inflation | [CPIAUCSL](https://fred.stlouisfed.org/series/CPIAUCSL) | Monthly | Monthly log change × 100 |
| Policy rate | [FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS) | Monthly | Level in percent; responses in percentage points |
| Mortgage rate | [MORTGAGE30US](https://fred.stlouisfed.org/series/MORTGAGE30US) | Weekly | Calendar-month average in percent; responses in percentage points |
| Housing starts | [HOUST](https://fred.stlouisfed.org/series/HOUST) | Monthly | Log level × 100 |

The four FRED series and original agencies are documented in [data/README.md](data/README.md). The selected level sample is January 1990–September 2025. After computing monthly CPI inflation, 428 monthly observations remain; two VAR lags leave 426 estimation observations, April 1990–September 2025.

## Model Specification

The model is a four-variable Bayesian SVAR with two lags (VAR(2)) and an intercept.

The variable order is inflation, federal funds rate, mortgage rate, and log housing starts. Inflation is `100 * log(CPI).diff()`, rates are in percentage points, and starts are `100 * log(HOUST)`. Weekly mortgage observations are averaged by calendar month. The model scales each series by its sample standard deviation without subtracting its mean.

The prior is a conjugate matrix-normal/inverse-Wishart prior with Minnesota-style lag shrinkage. The first own-lag prior mean is 0.8; other coefficient means are zero. Row variances are 100 for the intercept, 0.2² for first lags and (0.2/2)² for second lags. The covariance prior has scale 0.1 times the identity and seven degrees of freedom. This is a shrinkage specification, not a claim to use every feature of a canonical Minnesota prior.

Four Gibbs chains each use 1,000 warmup draws and 2,000 retained draws, with seed 6411. Cholesky identification follows the stated order. A policy shock is normalized in each draw to raise the policy rate by 0.25 percentage points on impact. Inflation cannot respond within that month under this ordering; mortgage rates and starts can. Responses cover months 0–24 and are transformed back to original units. Intervals are pointwise 16th–84th posterior percentiles (68%), not frequentist confidence intervals.

## Main Findings

| Response | Median | 68% credible interval |
| --- | ---: | ---: |
| Mortgage rate, month 6 (percentage points) | 0.0469 | [0.0340, 0.0592] |
| Housing starts, month 12 (100 log units, approximately percent) | 0.5470 | [0.0405, 1.0581] |
| Housing starts, month 24 (100 log units, approximately percent) | 0.3919 | [-0.1348, 0.9529] |

The positive housing response does not establish that higher rates cause more construction. It is conditional on this small model and its identification assumptions. Exact percent changes can be obtained as `100 * (exp(response / 100) - 1)`; the article uses the usual small-change approximation.

All 8,000 retained draws enter the main results. Of these, 7,939 (99.2375%) have companion roots inside the unit circle. The stable-only summary is a sensitivity check, not a replacement posterior: the month-12 starts median is about 0.5449, compared with 0.5470 using all draws.

## Impulse Response Functions

![Posterior median responses to a 0.25-percentage-point policy-rate shock, with 68% credible intervals](results/impulse-responses.png)

The lines show posterior medians, and the shaded bands show pointwise 68% credible intervals over 24 months. Housing-starts responses use 100 log units, approximately percent changes.

## MCMC Convergence Diagnostics

![Policy-rate own-lag coefficient traces for four Gibbs chains](results/trace.png)

The plot shows the policy-rate own-lag coefficient after warmup for each chain. Numerical R-hat and effective sample size results for four selected quantities are saved in `results/diagnostics.csv`. These checks do not establish convergence for every model parameter.

## Output Files

- `monthly_transformed.csv`: the 428 transformed monthly observations used to build lags.
- `irf_summary.csv`: main medians and 68% intervals for all four variables and 25 horizons.
- `irf_summary_stable.csv`: the same summary restricted to stable draws.
- `diagnostic_chains.csv`: four selected parameter/response quantities for each retained draw. These are simulation diagnostics, not individual-level records.
- `diagnostics.csv`: classical `coda` Gelman–Rubin R-hat and effective sample size for those four quantities. R-hat is approximately 1.0000–1.0005; ESS is about 7,301–8,306. Estimated ESS can exceed the number of retained draws.
- `analysis_summary.json`: sample dates, counts, settings, and stability share.
- `impulse-responses.png`: the final four-panel impulse-response figure.
- `trace.png`: the policy own-lag coefficient trace across four chains.
- Environment files: Python/package versions and R session information.

The primary estimation code and saved main outputs match the website's final analysis. This standalone version additionally exports the stable-only check and run metadata. Its wrapper runs the R diagnostics automatically. Neither running it nor opening this project changes the website.

## Limitations

The four chains start from the same coefficient/covariance values, and the reported classical R-hat and ESS cover selected quantities only. They are useful checks, not proof of convergence of every parameter. The model uses a fixed lag length, ordering and prior, with no alternative-ordering causal robustness claim. Recursive ordering cannot separate all policy information effects from an unexpected policy intervention. Omitted demand factors, changing policy regimes, near-zero policy rates, and source-method changes can affect the interpretation. Stability sensitivity does not resolve these identification problems. Public historical series can also be revised; use the included snapshots to reproduce this version.
