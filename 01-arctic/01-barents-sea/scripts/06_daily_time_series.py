from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "barents_daily_mean_sst.csv"

START_YEAR = 1982
END_YEAR = 2025

def calculate_daily_mean_sst(ds):
    weights = np.cos(np.deg2rad(ds.lat))

    weighted_sst = ds["sst"].weighted(weights)

    daily_mean = weighted_sst.mean(
        dim=("lat", "lon"),
        skipna=True,
    )
    return daily_mean

records = []

for year in range(START_YEAR, END_YEAR + 1):
    print(f"Processing {year}...")

    for month in range(1, 13):
        file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        with xr.open_dataset(file) as ds:
            daily_mean = calculate_daily_mean_sst(ds)

            for time, value in zip(
                daily_mean.time.values,
                daily_mean.values,
            ):
                records.append(
                    {
                        "date": pd.Timestamp(time),
                        "mean_sst": float(value),
                    }
                )

df = pd.DataFrame(records)
df = df.sort_values("date").reset_index(drop=True)

df.to_csv(OUTPUT_FILE, index=False)

print("\nDaily time series created.")
print("Rows:", len(df))
print("Start:", df["date"].min())
print("End:", df["date"].max())
print("Saved to:", OUTPUT_FILE)

print("\n--- Validation ---")

print("Duplicate dates:", df["date"].duplicated().sum())
print("Missing SST values:", df["mean_sst"].isna().sum())

expected_dates = pd.date_range(
    start=df["date"].min(),
    end=df["date"].max(),
    freq="D"
)

missing_dates = expected_dates.difference(df["date"])

print("Missing dates:", len(missing_dates))

print(
    "SST range:",
    round(df["mean_sst"].min(), 2),
    "to",
    round(df["mean_sst"].max(), 2),
    "°C"
)
