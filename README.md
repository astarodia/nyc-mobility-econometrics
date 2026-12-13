# NYC Mobility | Weather & Applied Econometrics

Independent portfolio case study · R · Power BI · DAX · Python

## Executive summary

How does daily public transit ridership differ across precipitation conditions after accounting for the calendar and weather? This observational study joins MTA ridership estimates and NOAA Central Park weather observations for January 1, 2023–October 31, 2026. It uses 1,400 consecutive daily observations and separate log-linear regressions for subway, bus and their ratio.

| Metric | Result |
|---|---:|
| Daily observations | 1,400 |
| Mean daily subway trips | 3,372,529 |
| Mean daily bus trips | 1,157,353 |
| High-precipitation days (≥10 mm) | 142 |
| Subway: high vs dry, adjusted difference | −7.62% (95% CI −10.06% to −5.11%) |
| Bus: high vs dry, adjusted difference | −9.59% (95% CI −12.28% to −6.81%) |
| Subway/bus ratio: high vs dry | +2.18% (95% CI +1.35% to +3.01%) |

These are associations in conditional geometric means, not causal effects or a forecast. Ridership measures trips rather than unique passengers. The ratio does not identify individual mode switching.

## Dashboard previews

Actual Power BI Desktop screenshots of the V3 report, captured with the full descriptive sample selected. The embedded regression results use the original fixed estimation sample.

### 01 — Urban Mobility Overview
![Urban mobility overview](images/01-urban-mobility-overview.png)

### 02 — Weather & Travel Patterns
![Weather and travel patterns](images/02-weather-travel-patterns.png)

### 03 — Econometric Regression
![Econometric regression and confidence intervals](images/03-econometric-regression.png)

### 04 — Robustness & Diagnostics
![Robustness and residual diagnostics](images/04-robustness-diagnostics.png)

## Key econometric results

![Six adjusted contrasts and 95% confidence intervals](figures/coefficient-forest.png)

The unadjusted log-model difference for high precipitation is −15.32% for subway and −16.75% for bus. After adjustment, it is −7.62% and −9.59%, respectively. The ratio contrast for moderate precipitation is +0.46% (95% CI −0.05% to +0.97%); its interval includes zero. The high-precipitation ratio contrast is positive, but neither contrast establishes individual mode substitution.

![Residual autocorrelation across 28 daily lags](figures/residual-acf.png)

Lag-1 residual autocorrelation is 0.431 for subway and 0.374 for bus. This is descriptive evidence of remaining serial dependence and supports using autocorrelation-robust inference. It does not establish that seven HAC lags fully resolve all uncertainty. The 14- and 28-lag sensitivity estimates are also reported.

## Power BI report

Open `PowerBI/MovilidadNY.pbip` in a recent Windows Power BI Desktop version with the enhanced PBIR report format enabled. Extract the whole archive first. Keep the `.Report` and `.SemanticModel` directories next to the `.pbip`. Refresh if the visuals initially have no values. Data are embedded in the Power Query partitions; no connection to local CSV paths or R installation is required to display them.

| Page | Purpose |
|---|---|
| Urban Mobility Overview | Sample size, daily averages, high-precipitation share, monthly trends and yearly comparisons. |
| Weather & Travel Patterns | Counts and mean trips by precipitation band, quarterly mean daily precipitation and temperature summaries. |
| Econometric Regression | Adjusted differences for moderate and high precipitation, exact 95% intervals, R² and interpretation. |
| Robustness & Diagnostics | Alternative thresholds and exclusions, HAC sensitivity, residual autocorrelation at 1–28 daily lags and weekend interaction estimates. |

The first two pages have descriptive filters; the 2026 annual group covers January–October only. The last two pages display the fixed outputs of the original R estimation. The page 3 forest plot is a fixed, locally embedded figure generated directly from the archived R estimates, with 95% confidence intervals. The native Power BI table beneath it shows the same values rounded to two decimals. Page 4 contains an eight-row sensitivity summary and a native ACF line chart. The report does not re-run R when a filter is changed. Cross-selection between visuals may change the displayed subset, not the estimated coefficients.

## Econometric specification

For each outcome, estimate OLS with the natural logarithm of daily trips as the dependent variable (log subway minus log bus for the ratio). Regressors include categorical precipitation, month-year fixed effects, weekday indicators, observed US federal holidays, mean temperature approximated by (TMAX+TMIN)/2 and its square, and a snow indicator. Temperature is centered at 15°C and rescaled by 10. The reference category is less than 1 mm; moderate precipitation is 1 to less than 10 mm, and high precipitation is at least 10 mm. These are operational thresholds, not official weather classifications.

Use Newey–West HAC standard errors with a Bartlett kernel, 7 calendar lags and n/(n−k) scaling; report asymptotic 95% confidence intervals. Transform estimates and interval endpoints with 100 × (exp(β) − 1). The robustness analysis uses 14/28 lags, 5/15 mm thresholds, sample exclusions and an unadjusted specification. Different thresholds define different contrasts. Weekend interactions compare the precipitation contrasts on the log scale; the displayed intervals include zero. Residual ACF is calculated as the centered lag-k cross-product divided by the centered lag-zero sum of squares (k = 1,...,28). This is an in-sample diagnostic, not evidence of forecast performance.

## Reproduce and verify

From the extracted project root:

```sh
Rscript Codigo/analisis.R .
python -m pip install -r requirements.txt
python Codigo/verificacion.py
python Codigo/auditoria_v3.py
```

The R script uses base R and regenerates the result CSVs. The original Python script independently checks the six principal coefficients and HAC standard errors. The V3 audit independently reconstructs all 29 reported contrasts, HAC errors, interval endpoints, p-values, sample sizes and R², as well as both original residual series; it regenerates both figures and the ACF CSV. The audit and figures are based on the archived extract, not a live API retrieval. To change the report's embedded snapshot after re-estimation, the Power BI tables and registered forest-plot image must be rebuilt from the new outputs; a Power BI refresh alone reloads the existing embedded snapshot.

## Data sources and attribution

- [MTA Daily Ridership and Traffic: Beginning 2020](https://data.ny.gov/d/sayj-mze2), Metropolitan Transportation Authority, NY Open Data. Uses the exact published `Subway` and `Bus` labels from the archived extract; does not separately add the Staten Island Railway series. See [NY Open Data terms](https://data.ny.gov/dataset/OPEN-NY-Terms-Of-Use/77gx-ii52).
- [NOAA NCEI GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily), Central Park station USW00094728, daily PRCP, TMAX, TMIN and SNOW. Precipitation includes liquid-equivalent frozen precipitation. [Federal catalog license metadata](https://catalog.data.gov/dataset/global-historical-climatology-network-daily-ghcn-daily-version-3) identifies CC0 for the NOAA dataset.
- [US OPM federal holidays](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/), observed dates generated with pandas' USFederalHolidayCalendar. Exact dates are included.
- [Newey and West](https://www.nber.org/papers/t0055), HAC covariance estimation.

The source CSVs and original R output snapshot are retained unchanged. The report is independent and not endorsed by MTA, NOAA or OPM. Source data remain subject to their respective terms. The MTA [open data plan](https://www.mta.info/document/168346) describes open data as freely usable and shareable, and the [federal catalog](https://catalog.data.gov/dataset/mta-daily-ridership-and-traffic-beginning-2020) marks this dataset as public. NOAA GHCN-Daily [open-data registry](https://registry.opendata.aws/noaa-ghcn/) identifies CC0. These are favorable indicators; the full Open NY terms PDF was not accessible in the review, and no new data license is asserted here. Retain attribution and check the applicable terms before public redistribution. The source describes Subway as including Staten Island Railway; the separate SIR series is not added a second time.

The dataset-specific MTA catalog entry lists its license as unspecified (reviewed December 13, 2026). Keep the complete package private pending confirmation of applicable redistribution terms.

## Limitations and operational relevance

Central Park is one weather station. Service disruptions, local events and other time-varying factors are not controlled. Observational associations do not establish causality. A future operational forecasting experiment should compare a calendar-only model against one incorporating genuinely available weather forecasts, using temporal holdout periods and avoiding leakage. This report has not performed that experiment.

## Files

- `Data/`: archived input extracts and calendar dates.
- `Codigo/`: original R analysis, independent Python verification and V3 extended audit/figure generation.
- `Resultados/`: original regression, residual and quality-control outputs, plus the V3 audit and ACF CSV.
- `images/`: actual Power BI Desktop dashboard screenshots.
- `figures/`: statistical figures generated from the original results (not dashboard screenshots).
- `requirements.txt`: Python dependencies.
- `PowerBI/`: editable four-page Power BI project with embedded snapshot.
- `VALIDATION.md`: checks performed and remaining Desktop tests.
