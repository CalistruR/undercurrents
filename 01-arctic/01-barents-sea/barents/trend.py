"""Anomalies and linear trend statistics for the annual SST series.

These are the calculations that scripts 05 and 06 share. Each function does
one step of the method, so it can be tested on a small example by hand.
"""

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass
class LinearFit:
    """Ordinary least squares line y = intercept + slope * x."""

    slope: float
    intercept: float
    fitted: np.ndarray
    residuals: np.ndarray
    sse: float  # sum of squared residuals
    tss: float  # total sum of squares around the mean of y
    r_squared: float
    slope_se: float  # standard error of the slope
    ci_low: float  # t-based confidence interval of the slope
    ci_high: float
    n: int


@dataclass
class HacFit:
    """Slope with a standard error that allows for autocorrelated residuals."""

    slope: float
    slope_se: float
    ci_low: float
    ci_high: float
    cov_params: np.ndarray  # 2 x 2 covariance matrix of (intercept, slope)
    maxlags: int


def daily_anomaly(sst):
    """Daily anomaly = value minus the mean of the same calendar day over all years.

    sst is a pandas Series with a date index.
    """
    month_day = sst.index.strftime("%m-%d")
    climatology = sst.groupby(month_day).transform("mean")
    return sst - climatology


def annual_mean(series):
    """Average a daily series within each year. Returns one value per year."""
    annual = series.groupby(series.index.year).mean()
    annual.index.name = "year"
    return annual


def fit_linear_trend(x, y, confidence=0.95):
    """Least squares line with R squared and a t-based interval for the slope."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(y)

    slope, intercept = np.polyfit(x, y, 1)
    fitted = intercept + slope * x
    residuals = y - fitted

    sse = float(np.sum(residuals**2))
    tss = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1 - sse / tss

    residual_variance = sse / (n - 2)
    sxx = float(np.sum((x - np.mean(x)) ** 2))
    slope_se = float(np.sqrt(residual_variance / sxx))

    t_critical = stats.t.ppf(0.5 + confidence / 2, n - 2)

    return LinearFit(
        slope=float(slope),
        intercept=float(intercept),
        fitted=fitted,
        residuals=residuals,
        sse=sse,
        tss=tss,
        r_squared=float(r_squared),
        slope_se=slope_se,
        ci_low=float(slope - t_critical * slope_se),
        ci_high=float(slope + t_critical * slope_se),
        n=n,
    )


def lag_autocorrelation(residuals, lag):
    """Correlation between the residuals and the residuals shifted by lag steps."""
    residuals = np.asarray(residuals, dtype=float)
    return float(np.corrcoef(residuals[:-lag], residuals[lag:])[0, 1])


def hac_trend(x, y, maxlags):
    """Slope and Newey-West (HAC) uncertainty. The interval uses the normal distribution."""
    import statsmodels.api as sm

    design = sm.add_constant(np.asarray(x, dtype=float))
    model = sm.OLS(np.asarray(y, dtype=float), design).fit(
        cov_type="HAC", cov_kwds={"maxlags": maxlags}
    )
    low, high = model.conf_int()[1]

    return HacFit(
        slope=float(model.params[1]),
        slope_se=float(model.bse[1]),
        ci_low=float(low),
        ci_high=float(high),
        cov_params=np.asarray(model.cov_params()),
        maxlags=maxlags,
    )


def confidence_band(x, fitted, cov_params, z_critical=1.96):
    """Lower and upper edge of the confidence band around the fitted line."""
    design = np.column_stack([np.ones(len(x)), np.asarray(x, dtype=float)])
    variance = np.einsum("ij,jk,ik->i", design, cov_params, design)
    se = np.sqrt(np.maximum(variance, 0))
    return fitted - z_critical * se, fitted + z_critical * se
