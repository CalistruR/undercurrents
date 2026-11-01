# Barents Pulse 🌊❄️

An exploration of sea-surface temperature variability in the Barents Sea using NOAA OISST v2.1.

The project follows the Barents Sea from a single-day exploration to a 40-year analysis of its spatial and temporal variability, with the longer-term goal of identifying dominant patterns and building predictive models.

## Data

*NOAA Optimum Interpolation Sea Surface Temperature (OISST) v2.1*

Daily global observations on a 0.25° × 0.25° grid, available from 1981 to the present.

The analysis uses:

- Sea-surface temperature (sst)
- SST anomaly (anom)
- Estimated SST uncertainty (err)
- Sea-ice concentration (ice)

Raw NetCDF data are not stored in the repository.

## Milestones

### 01 — First Look ✓

Exploration of OISST for *1 January 2024* over the Barents Sea (68–80°N, 15–60°E).

The first look examines the dataset structure, SST spatial patterns, missing data, sea ice, SST anomalies, uncertainty, and the relationship between sea ice and near-freezing SST.

### 02 — 40 Years

Analysis of Barents Sea sea-surface temperatures from 1982 to 2025, including historical time series, the seasonal cycle, anomalies, ang-term warming.

The statistical analysis found a warming trend of +303°C per decade, with a HAC adjusted 95% confidence interval of [+0.219, +0.388]°C per decade.

Historical SST animation is the next step.

## Repository

```text
data/        Raw and processed data (not tracked)
notebooks/   Exploratory notebooks
scripts/     Reproducible analyses
src/         Reusable project code
figures/     Project outputs
```

## Data source

NOAA/NCEI Optimum Interpolation Sea Surface Temperature (OISST) v2.1  
Daily 0.25° × 0.25° AVHRR product.

Dataset: https://www.ncei.noaa.gov/products/optimum-interpolation-sst

DOI: https://doi.org/10.25921/RE9P-PT57

