# ==========================================
# 01 — Imports
# ==========================================

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import t
import statsmodels.api as sm


# ==========================================
# 02 — Load SST data
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FIGURES_DIR = (
    PROJECT_ROOT
    / "figures"
    / "milestone_02_historical_analysis"
)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "barents_daily_mean_sst.csv"
)

df = pd.read_csv(DATA_FILE, parse_dates=["date"])


# ==========================================
# 03 — Calculate daily SST anomalies
# ==========================================

df["month_day"] = df["date"].dt.strftime("%m-%d")

daily_climatology = (
    df.groupby("month_day")["mean_sst"]
    .mean()
)

df["climatology"] = (
    df["month_day"].map(daily_climatology)
)

df["sst_anomaly"] = (
    df["mean_sst"] - df["climatology"]
)


# ==========================================
# 04 — Calculate annual mean anomalies
# ==========================================

df["year"] = df["date"].dt.year

annual_anomaly = (
    df.groupby("year")["sst_anomaly"]
    .mean()
)

print("Annual observations:", len(annual_anomaly))
print("Start year:", annual_anomaly.index.min())
print("End year:", annual_anomaly.index.max())


# ==========================================
# 05 — Prepare regression variables
# ==========================================

x = annual_anomaly.index.to_numpy() - 1982
y = annual_anomaly.to_numpy()

print("\nTime variable (first five):", x[:5])
print("SST anomalies (first five):", y[:5])


# ==========================================
# 06 — Fit linear regression
# ==========================================

slope, intercept = np.polyfit(x, y, 1)

trend_per_decade = slope * 10

print("\nLinear regression results:")
print("Slope:", round(slope, 5), "°C/year")
print("Intercept:", round(intercept, 5), "°C")
print("Trend:", round(trend_per_decade, 3), "°C/decade")


# ==========================================
# 07 — Calculated fitted SST anomalies
# ==========================================

y_pred = intercept + slope * x

print("\nFitted SST anomalies (first five):", y_pred[:5])


# ==========================================
# 08 — Calculate regression residuals
# ==========================================

residuals = y - y_pred

print("\nRegression residuals (first five):", residuals[:5])


# ==========================================
# 09 — Evaluate regression fit
# ==========================================

sse = np.sum(residuals ** 2)

tss = np.sum((y - np.mean(y)) ** 2)

r_squared = 1 - (sse / tss)

print("\n R-squared:", round(r_squared, 4))


# ==========================================
# 10 — Calculate slope standard error
# ==========================================

n = len(y)

residual_variance = sse / (n - 2)

sxx = np.sum((x - np.mean(x)) ** 2)

slope_se = np.sqrt(residual_variance / sxx)

print("\n Slope standard error:", slope_se)
print("\n Slope standard error per decade:", slope_se * 10)


# ==========================================
# 11 — Calculate 95% confidence interval
# ==========================================

degrees_of_freedom = n - 2
t_critical = t.ppf(0.975, degrees_of_freedom)

ci_lower = slope - t_critical * slope_se
ci_upper = slope + t_critical * slope_se

print("\n95% confidence interval (°C/decade):")
print("Lower bound:", round(ci_lower * 10, 4))
print("Upper bownd:", round(ci_upper * 10, 4))


# ==========================================
# 12 — Check residual autocorrelation
# ==========================================

lag1_corr = np.corrcoef(
    residuals[:-1],
    residuals[1:]
)[0, 1]

print("\nLag-1 residual autocorrelation:", round(lag1_corr, 4))


# ==========================================
# 13 — HAC-adjusted trend uncertainty
# ==========================================

X = sm.add_constant(x)

model = sm.OLS(y, X).fit(
    cov_type="HAC",
    cov_kwds={"maxlags": 1}
)

hac_slope = model.params[1]
hac_se = model.bse[1]
hac_ci = model.conf_int()[1]

print("\nHAC-adjusted regression results:")
print("slope:", round(hac_slope * 10, 4), "(°C/decade)")
print("standard error:", round(hac_se * 10, 4), "(°C/decade)")
print("95% CI lower:", round(hac_ci[0] * 10, 4), "(°C/decade)")
print("95% CI upper:", round(hac_ci[1] * 10, 4), "(°C/decade)")


# ==========================================
# 14 — HAC lag sensitivity analysis
# ==========================================

print("\nHAC sensitivity analysis:")

for lag in [1, 2, 3, 4]:
    model_lag = sm.OLS(y, X).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": lag}
    )

    se_decade = model_lag.bse[1] * 10
    ci_decade = model_lag.conf_int()[1] * 10

    print(
        f"Lag {lag}: "
        f"SE = {se_decade:.4f}, "
        f"95% CI = [{ci_decade[0]:.4f}, {ci_decade[1]:.4f}]"
    )


# ==========================================
# 15 - Plot regression residuals
# ==========================================

years = annual_anomaly.index.to_numpy()

plt.figure(figsize=(12, 5))

plt.plot(years, residuals, marker="o", linewidth=1.5)

plt.axhline(0, color="black", linestyle="--", linewidth=1)

plt.xlabel("Year")
plt.ylabel("SST anomaly residual (°C)")
plt.title("Barents Sea — Linear Regression Residuals (1982–2025)")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "barents_regression_residuals_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ==========================================
# 16 - Residual autocorrelation by lag
# ==========================================

print("\nResidual autocorrelation by lag:")

for lag in range(1, 6):
    correlation = np.corrcoef(
        residuals[:-lag],
        residuals[lag:]
    )[0, 1]

    print(f"Lag {lag}: {correlation:.4f}")


# ==========================================
# 17 - Visualize annual SST warming trend
# ==========================================

fig, ax = plt.subplots(figsize=(12, 6))

# Observed annual SST anomalies
ax.plot(
    years,
    y,
    color="#3A86A8",
    marker="o",
    markersize=4,
    linewidth=1.5,
    label="Observed annual SST anomaly"
)

# Fitted linear regression trend
ax.plot(
    years,
    y_pred,
    color="#D95F45",
    linewidth=2.5,
    label=f"Linear trend: +{trend_per_decade:.3f} °C/decade"
)

# HAC-adjusted confidence band for the fitted trend
cov_beta = model.cov_params()

fitted_variance = np.einsum(
    "ij,jk,ik->i",
    X, cov_beta, X
)

fitted_se = np.sqrt(np.maximum(fitted_variance, 0))

z_critical = 1.96

band_lower = y_pred - z_critical * fitted_se
band_upper = y_pred + z_critical * fitted_se

ax.fill_between(
    years,
    band_lower,
    band_upper,
    color="#D95F45",
    alpha=0.15,
    label="95% HAC confidence band"
)

# Zero-anomaly reference line
ax.axhline(
    0,
    color="#777777",
    linestyle="--",
    linewidth=1,
    alpha=0.7
)

# Labels and title
ax.set_title(
    "Barents Sea | Annual Sea Surface Temperature Anomalies",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Year", fontsize=12)
ax.set_ylabel("SST anomaly (°C)", fontsize=12)

ax.set_xlim(1982, 2025)

# Clean styling
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(axis="y", alpha=0.2)

ax.legend(frameon=False, fontsize=10)

# Statistical annotation
ax.text(
    0.02, 0.96,
    f"1982–2025 | R² = {r_squared:.3f}",
    transform=ax.transAxes,
    fontsize=10,
    verticalalignment="top"
)

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "barents_annual_sst_trend_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
