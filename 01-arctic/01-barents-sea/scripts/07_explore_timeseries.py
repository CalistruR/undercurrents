# ============================================================
# 01 — Imports
# ============================================================

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# 02 — Load and inspect SST data
# ============================================================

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

print(df.head())
print()
print(df.tail())
print()
print(df["mean_sst"].describe())


# ============================================================
# 03 — Daily SST time series
# ============================================================

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    df["date"],
    df["mean_sst"],
    linewidth=0.5
)

ax.set_title("Barents Sea Daily Mean SST, 1982–2025")
ax.set_xlabel("Year")
ax.set_ylabel("Sea Surface Temperature (°C)")

fig.tight_layout()

fig.savefig(
    FIGURES_DIR / "barents_daily_sst_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 04 — Monthly SST climatology and seasonal cycle
# ============================================================

df["month"] = df["date"].dt.month

monthly_climatology = (
    df.groupby("month")["mean_sst"]
    .mean()
)

print("\nMonthly climatology:")
print(monthly_climatology)

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(
    monthly_climatology.index,
    monthly_climatology.values,
    marker="o"
)

ax.set_title("Barents Sea Mean Seasonal Cycle, 1982–2025")
ax.set_xlabel("Month")
ax.set_ylabel("Sea Surface Temperature (°C)")

ax.set_xticks(range(1, 13))

fig.tight_layout()

fig.savefig(
    FIGURES_DIR / "barents_seasonal_cycle_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 05 — Daily climatology and SST anomalies
# ============================================================

df["month_day"] = df["date"].dt.strftime("%m-%d")

daily_climatology = (
    df.groupby("month_day")["mean_sst"]
    .mean()
)

df["climatology"] = df["month_day"].map(daily_climatology)

df["sst_anomaly"] = (
    df["mean_sst"] - df["climatology"]
)


# ============================================================
# 06 — Daily SST anomaly visualization
# ============================================================

print("\nAnomaly statistics:")
print(df["sst_anomaly"].describe())

print(
    "\nMean anomaly:",
    df["sst_anomaly"].mean()
)

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    df["date"],
    df["sst_anomaly"],
    linewidth=0.5
)

ax.axhline(
    0,
    linewidth=1
)

ax.set_title("Barents Sea Daily SST Anomalies, 1982–2025")
ax.set_xlabel("Year")
ax.set_ylabel("SST Anomaly (°C)")

fig.tight_layout()

fig.savefig(
    FIGURES_DIR / "barents_daily_sst_anomalies_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 07 — Annual mean SST anomalies
# ============================================================

df["year"] = df["date"].dt.year

annual_anomaly = (
    df.groupby("year")["sst_anomaly"].mean()
)

print("\nAnnual mean SST anomalies:")
print(annual_anomaly)

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    annual_anomaly.index,
    annual_anomaly.values,
    marker="o",
    linewidth=1.5
)

ax.axhline(
    0,
    linewidth=1
)

ax.set_title("Barents Sea Annual Mean SST Anomalies, 1982-2025")
ax.set_xlabel("Year")
ax.set_ylabel("SST Anomaly (°C)")

fig.tight_layout()

fig.savefig(
    FIGURES_DIR / "barents_annual_sst_anomalies_1982_2025.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 08 — Positive and negative anomaly frequency
# ============================================================

positive_years = annual_anomaly[annual_anomaly > 0]
negative_years = annual_anomaly[annual_anomaly < 0]

print("\nPositive anomaly years:")
print(positive_years)

print("\nNegative anomaly years:")
print(negative_years)

print("\nTotal positive years:", len(positive_years))
print("Total negative years:", len(negative_years))


# ============================================================
# 09 — Early vs. late period comparison
# ============================================================

early = annual_anomaly.loc[1982:2003]
late = annual_anomaly.loc[2004:2025]

print("\n1982–2003:")
print("Positive years:", (early > 0).sum())
print("Negative years:", (early < 0).sum())
print("Mean anomaly:", round(early.mean(), 3))

print("\n2004–2025:")
print("Positive years:", (late > 0).sum())
print("Negative years:", (late < 0).sum())
print("Mean anomaly:", round(late.mean(), 3))


# ============================================================
# 10 — Positive anomaly persistence
# ============================================================

positive_runs = []
current_run = []

for year, anomaly in annual_anomaly.items():

    if anomaly > 0:
        current_run.append(year)

    else:
        if current_run:
            positive_runs.append(current_run)
            current_run = []

if current_run:
    positive_runs.append(current_run)

print("\nConsecutive positive anomaly periods:")

for run in positive_runs:
    print(
        f"{run[0]}–{run[-1]}: "
        f"{len(run)} consecutive years"
    )

longest_run = max(positive_runs, key=len)

print("\nLongest positive anomaly sequence:")
print(
    f"{longest_run[0]}–{longest_run[-1]}: "
    f"{len(longest_run)} years"
)
