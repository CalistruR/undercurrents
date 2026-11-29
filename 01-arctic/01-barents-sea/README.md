# Barents Pulse

**Sea surface temperature in the Barents Sea, 1982 to 2025.**
Part of [Undercurrents](../../README.md), a collection of ocean data science projects.

![Annual SST anomaly of the Barents Sea with linear trend](figures/milestone_02_historical_analysis/barents_annual_sst_trend_1982_2025.png)

## Result

The Barents Sea surface warmed by **+0.317 °C per decade** between 1982 and 2025, about 1.4 °C over the 44 years.

| | Estimate | 95% interval |
|---|---|---|
| Trend (least squares) | +0.317 °C per decade | 0.229 to 0.404 |
| Trend with autocorrelation-robust error (HAC, lag 1) | +0.317 °C per decade | 0.227 to 0.406 |

- The straight-line trend explains 56% of the year-to-year variation in the annual mean anomaly (R² = 0.56).
- The residuals are mildly autocorrelated (lag 1: 0.33), so the interval is computed with a Newey-West (HAC) standard error. The interval hardly changes between lags 1 to 4 (standard error 0.042 to 0.046 °C per decade), so the result does not depend on that choice.
- The domain is the IHO definition of the Barents Sea, not an arbitrary box (see below).

## Data

- **NOAA OISST**, daily sea surface temperature on a 0.25° grid, from the NOAA Physical Sciences Laboratory high-resolution files (`sst.day.mean`). SST values of version 2 and version 2.1 are identical for September 1981 to December 2015 (NCEI); later years are version 2.1.
- Reference: Huang, B. et al. (2021), *Improvements of the Daily Optimum Interpolation Sea Surface Temperature (DOISST) Version 2.1*, Journal of Climate 34, 2923 to 2939.
- The data are not stored in this repository. Script 02 downloads them.

## Study domain

The analysis uses the rectangle that bounds the IHO definition of the Barents Sea (*Limits of Oceans and Seas*, IHO Special Publication 23, 3rd edition 1953, entry 7), rounded outward to the 0.25° grid:

| | Latitude | Longitude |
|---|---|---|
| Analysis domain | 68.0 to 81.25 °N | 16.25 to 68.75 °E |
| Archive box (downloaded once) | 60 to 85 °N | 0 to 80 °E |

The archive box is larger on purpose. It holds the analysis domain, the wider frame for future animations and the water upstream of the Barents Sea, so smaller areas can be cut from it later without downloading again.

## Method

1. **Daily series.** Mean SST over the analysis domain for every day, weighted by cos(latitude) because 0.25° cells get smaller toward the pole. Land cells are ignored.
2. **Anomalies.** For each calendar day, the mean over all 44 years is subtracted (the climatology). The annual anomaly is the mean of that year's daily anomalies, which gives 44 numbers.
3. **Linear trend.** Ordinary least squares on `x = year - 1982`. The standard error of the slope is `s / sqrt(Sxx)` with `s² = SSE / (n - 2)`, and the interval uses the t distribution with 42 degrees of freedom.
4. **Autocorrelation.** Residual autocorrelation is checked for lags 1 to 5. The trend uncertainty is then recomputed with a Newey-West (HAC) covariance, and its sensitivity to the lag is shown.

The shared calculations are in `barents/trend.py`. `tests/test_trend.py` checks them against a five-point example that can be done by hand (slope 0.14, SSE 0.064, R² 0.754).

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -e ".[dev]"

python scripts/02_download_archive.py --variables sst   # about 2 minutes per year
python scripts/03_verify_archive.py --variables sst
python scripts/04_daily_series.py
python scripts/05_explore_series.py
python scripts/06_trend_analysis.py

python -m pytest
```

The download can be stopped and started again: files that exist are skipped. `icec` (sea ice) and `err` (SST uncertainty) can also be downloaded with `--variables icec err`. They are not needed for the trend.

## Repository layout

```
barents/        domain, archive paths, shared trend calculations
scripts/        01 first look (exploratory), 02 to 06 the analysis pipeline
tests/          tests for the trend code
figures/        figures from the milestones
data/           local only (not in git)
```

## Milestone 1: first look

`01_first_look.py` is an exploratory test on a single day (1 January 2024) in a simple box of 68 to 80 °N and 15 to 60 °E. **This box is not the analysis domain.** Its figures are in `figures/milestone_01_first_look/`.

## Limitations

- OISST is an interpolated, blended product at 0.25° resolution. In ice-covered cells the SST is inferred from the sea-ice analysis, so the trend there reflects the ice product as well as the temperature.
- The analysis domain is a rectangle that bounds the IHO limits, so it includes some area outside the sea itself (land cells are masked).
- Forty-four annual values and one straight line: the trend is a description of this period, not a forecast, and it does not attribute the warming to a cause.

## Next

- Sea-ice concentration and a 3D monthly animation of the Barents Sea.
- Principal component analysis of the monthly anomaly fields.
- Machine learning on the same archive.

## Licence

Code: MIT. NOAA data are public; please cite the reference above.
