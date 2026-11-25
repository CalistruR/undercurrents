"""
Milestone 2 — Daily mean SST time series for the Barents Sea

Reads the monthly sst files from data/archive/sst/, cuts each one to the
analysis domain (barents/domain.py), and computes the area-weighted daily mean
(cells are weighted by cos(latitude) because 0.25 degree cells get smaller
towards the pole). Missing cells (land) are ignored.

Output:
    data/processed/barents_daily_mean_sst.csv                (columns: date, mean_sst)
    data/processed/barents_daily_mean_sst_metadata.json      (domain, source, date made)

If you pass a year range other than the full one, the output file names get
the years added, so a test run never overwrites the full time series.

    python scripts/06_daily_time_series.py                       (full run)
    python scripts/06_daily_time_series.py --start 1982 --end 1982   (test)
"""

import argparse
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import xarray as xr

from barents.archive import END_YEAR, PROCESSED_DIR, START_YEAR, archive_file
from barents.domain import LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, get_barents_domain


def parse_args():
    parser = argparse.ArgumentParser(description="Build the daily mean SST series.")
    parser.add_argument("--start", type=int, default=START_YEAR)
    parser.add_argument("--end", type=int, default=END_YEAR)
    return parser.parse_args()


def calculate_daily_mean_sst(ds):
    """Area-weighted mean over lat and lon for every day in ds."""
    weights = np.cos(np.deg2rad(ds.lat))
    return ds["sst"].weighted(weights).mean(dim=("lat", "lon"), skipna=True)


def main():
    args = parse_args()

    full_run = (args.start, args.end) == (START_YEAR, END_YEAR)
    tag = "" if full_run else f"_{args.start}_{args.end}"
    output_file = PROCESSED_DIR / f"barents_daily_mean_sst{tag}.csv"
    metadata_file = PROCESSED_DIR / f"barents_daily_mean_sst_metadata{tag}.json"
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    parts = []
    grid_info = {}

    for year in range(args.start, args.end + 1):
        print(f"Processing {year}...")

        for month in range(1, 13):
            with xr.open_dataset(archive_file("sst", year, month)) as ds:
                domain = get_barents_domain(ds)

                if not grid_info:
                    grid_info = {
                        "n_lat": int(domain.sizes["lat"]),
                        "n_lon": int(domain.sizes["lon"]),
                        "valid_cells_first_day": int(
                            domain["sst"].isel(time=0).notnull().sum()
                        ),
                    }

                parts.append(calculate_daily_mean_sst(domain).to_series())

    series = pd.concat(parts).sort_index()
    df = series.rename("mean_sst").rename_axis("date").reset_index()
    df.to_csv(output_file, index=False)

    print("\nDaily time series created.")
    print("Rows:", len(df))
    print("Start:", df["date"].min())
    print("End:", df["date"].max())
    print("Saved to:", output_file)

    print("\n--- Validation ---")
    print("Duplicate dates:", df["date"].duplicated().sum())
    print("Missing SST values:", df["mean_sst"].isna().sum())

    expected_dates = pd.date_range(
        start=df["date"].min(), end=df["date"].max(), freq="D"
    )
    missing_dates = expected_dates.difference(df["date"])
    print("Missing dates:", len(missing_dates))

    print(
        "SST range:",
        round(df["mean_sst"].min(), 2),
        "to",
        round(df["mean_sst"].max(), 2),
        "°C",
    )

    metadata = {
        "description": "Area-weighted daily mean SST over the analysis domain",
        "domain": {
            "lat": [LAT_MIN, LAT_MAX],
            "lon": [LON_MIN, LON_MAX],
            "definition": "IHO Barents Sea, S-23 3rd edition (1953), rounded to the 0.25 degree grid",
        },
        "grid": grid_info,
        "years": [args.start, args.end],
        "n_days": len(df),
        "source": "NOAA OISST via PSL high-resolution files (sst.day.mean)",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    with open(metadata_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print("Metadata saved to:", metadata_file)


if __name__ == "__main__":
    main()