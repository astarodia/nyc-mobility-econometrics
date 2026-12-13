# V3 validation report

## Checks performed on the packaged files

- Independently reconstructed all 29 original reported regression contrasts using QR least squares and calendar-aligned Bartlett HAC. Checked log coefficients, standard errors, transformed estimates and 95% endpoints, p-values, sample sizes and R². Maximum absolute difference across numerical comparisons: approximately 1.55e-12 (tolerance 1e-8). Both original residual series match to less than 1e-9. The original R code, source data and output CSVs are unchanged from V2. R itself was not executed in this environment; the archived R output was independently audited in Python.
- The original verification script passed on all 1,400 dates; 1,011 dry, 247 moderate, 142 high precipitation days. No missing or duplicate dates in the analysis sample. The two modes have mean daily trips of 3,372,528.59 and 1,157,353.40.
- Decoded all six embedded M partitions. Daily values were matched to the archived daily and residual CSVs. Compared all 25 displayed regression rows (6 main, 16 sensitivity, 3 interaction) to the exact R output. The compact 8-row sensitivity table and ACF table were generated from those outputs. ACF lag 1: 0.4306366372 subway, 0.3741804048 bus.
- Checked 46 visual definitions, four page dimensions, field references and no visual-container overlaps. The registered forest image matches the independent figure file byte-for-byte. The forest plot is a static graphic by design because the regressions are fixed; the native table and ACF chart are report visuals. The two descriptive pages retain the V2 slicers.
- Verified English documentation, formula interpretation, units, source attribution, partial 2026 coverage and non-causal interpretation. Original data snapshot is unchanged, not re-downloaded from the live sources.

## Original Desktop acceptance checklist

This build environment does not run Power BI Desktop. The original checklist below was written before the user opened V3 on Windows. The new image binding, table formatting, labels and DAX rendering are structurally checked but not runtime-tested or fully validated against the official schemas. There may still be scrollbars or formatting differences depending on Desktop version, locale or zoom.

1. Extract V3 separately. Open `PowerBI/MovilidadNY.pbip` and click Refresh. Check all four pages for visual errors.
2. Page 1: 1,400 days, ~3,372,529 subway and ~1,157,353 bus trips, 10.1% high precipitation. Test year and day-type filters and clear them.
3. Page 2: 142 high-precipitation days; filter High and confirm 142 days, then clear. Quarterly weather chart should show 2023 Q1 through 2026 Q4 (October only in last quarter).
4. Page 3: −7.62%, −9.59%, +2.18% cards; forest plot shows six estimates and confidence intervals crossing zero only for moderate ratio contrast. Table includes all six rows; ensure no total row. If the forest image is blank, the exact plot is also available at `figures/coefficient-forest.png`; do not publish until repaired.
5. Page 4: eight sensitivity rows and three interaction rows; no total row. ACF should show 28 lags; confirm first values with tooltip (0.431 and 0.374). Check table column visibility. No filter should be interpreted as re-estimating the original models.
6. Source conditions: favorable open-data evidence, but full Open NY terms PDF not verified. Keep attribution and resolve source-specific terms before redistribution.

The packaged statistical PNG files are not screenshots of the report.

## Desktop evidence — December 13, 2026

User-supplied Windows Power BI Desktop screenshots show all four V3 pages rendering, including the forest plot, compact sensitivity table and ACF chart. Full-sample KPIs match the archived results at displayed precision. The Year slicer was tested on page 1: 2024 shows 366 days, 3,262,847 mean daily subway trips, 1,117,144 mean daily bus trips and 8.7% high-precipitation share. Monthly and annual visuals also respond to the selection. These observations confirm basic interactivity, not all filter combinations. The page 3 table retains a vertical scrollbar. Day-type and high-precipitation slicer checks and ACF tooltip checks are not independently confirmed by the supplied screenshots.

Four unfiltered screenshots are included under `images/`; only the interface outside the report canvas was cropped. Data, estimates and Power BI definitions are unchanged from V3. The user should clear the year filter before saving their local report.

## RStudio execution — December 13, 2026

The original econometric script was successfully executed in RStudio using R 4.6.2 on Windows. The resulting output contained 29 estimates and 11 variables.

The principal regression coefficients and corresponding confidence intervals were checked against the Power BI report, confirming agreement at the displayed precision. All 29 estimates were independently audited in Python.

## Data reuse review

The Open NY Terms of Use were reviewed on December 13, 2026. They generally permit lawful data reuse and sharing, subject to applicable conditions and intellectual property rights. The MTA dataset-specific license remains unspecified. Original source attribution is retained.
