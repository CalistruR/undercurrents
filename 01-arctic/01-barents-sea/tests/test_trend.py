"""Tests for barents/trend.py, using the five-point example from the trend notes."""

import numpy as np
import pandas as pd
import pytest

from barents.trend import (
    annual_mean,
    confidence_band,
    daily_anomaly,
    fit_linear_trend,
    hac_trend,
    lag_autocorrelation,
)

X = np.array([0, 1, 2, 3, 4])
Y = np.array([-0.2, 0.1, -0.1, 0.3, 0.4])


def test_line_matches_hand_calculation():
    fit = fit_linear_trend(X, Y)
    assert fit.slope == pytest.approx(0.14)
    assert fit.intercept == pytest.approx(-0.18)
    assert fit.sse == pytest.approx(0.064)
    assert fit.tss == pytest.approx(0.26)
    assert fit.r_squared == pytest.approx(0.7538, abs=1e-4)


def test_slope_uncertainty_matches_hand_calculation():
    fit = fit_linear_trend(X, Y)
    assert fit.slope_se == pytest.approx(0.0462, abs=1e-4)
    assert fit.ci_low == pytest.approx(-0.0070, abs=1e-3)
    assert fit.ci_high == pytest.approx(0.2870, abs=1e-3)


def test_residuals_sum_to_zero_and_are_uncorrelated_with_x():
    fit = fit_linear_trend(X, Y)
    assert fit.residuals.sum() == pytest.approx(0, abs=1e-12)
    assert np.dot(fit.residuals, X) == pytest.approx(0, abs=1e-12)


def test_lag_one_autocorrelation_of_toy_residuals():
    fit = fit_linear_trend(X, Y)
    assert lag_autocorrelation(fit.residuals, 1) == pytest.approx(-0.6535, abs=1e-4)


def test_anomalies_of_each_calendar_day_sum_to_zero_over_the_years():
    rng = np.random.default_rng(0)
    dates = pd.date_range("2001-01-01", "2003-12-31", freq="D")  # three non-leap years
    sst = pd.Series(rng.normal(size=len(dates)), index=dates)

    anomaly = daily_anomaly(sst)

    per_day = anomaly.groupby(anomaly.index.strftime("%m-%d")).sum()
    assert per_day.abs().max() == pytest.approx(0, abs=1e-12)


def test_annual_mean_gives_one_value_per_year():
    dates = pd.date_range("2001-01-01", "2003-12-31", freq="D")
    series = pd.Series(1.0, index=dates)
    result = annual_mean(series)
    assert list(result.index) == [2001, 2002, 2003]
    assert result.tolist() == [1.0, 1.0, 1.0]


def test_hac_keeps_the_ols_slope_and_gives_a_positive_error():
    pytest.importorskip("statsmodels")
    fit = fit_linear_trend(X, Y)
    hac = hac_trend(X, Y, maxlags=1)
    assert hac.slope == pytest.approx(fit.slope)
    assert hac.slope_se > 0
    assert hac.ci_low < hac.slope < hac.ci_high


def test_confidence_band_surrounds_the_line():
    fit = fit_linear_trend(X, Y)
    cov = np.array([[0.01, -0.002], [-0.002, 0.001]])
    lower, upper = confidence_band(X, fit.fitted, cov)
    assert np.all(lower < fit.fitted)
    assert np.all(upper > fit.fitted)
