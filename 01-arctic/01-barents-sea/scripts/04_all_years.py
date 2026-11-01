"""
Milestone 2 — Full historical download

Downloads monthly OISST v2 high-resolution SST for the Barents Sea
domain, 1982-2025, month by month to avoid OPeNDAP DAP failures.
"""

from pathlib import Path
from datetime import timedelta
import time

import xarray as xr

from src.domain import get_barents_domain

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_ROOT / "data" / "processed"

URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.day.mean.{year}.nc"

DAYS_IN_MONTH = {
    1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
    7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31,
}

START_YEAR = 1982
END_YEAR = 2025


def is_leap_year(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def download_month(ds, year, month, out_dir):
    out_file = out_dir / f"barents_sst_{year}_{month:02d}.nc"

    if out_file.exists():
        print(f"Skipping {out_file.name} (already exists)")
        return

    days = DAYS_IN_MONTH[month]
    if month == 2 and is_leap_year(year):
        days = 29

    start = f"{year}-{month:02d}-01"
    end = f"{year}-{month:02d}-{days:02d}"

    monthly = get_barents_domain(ds, lat_range=(68, 82), lon_range=(10, 70)).sel(
        time=slice(start, end)
    )
    monthly = monthly.load()
    monthly.attrs.pop("_NCProperties", None)

    monthly.to_netcdf(out_file, engine="h5netcdf")
    print(f"Saved {out_file.name}")


def download_year_with_retry(year, out_dir, attempts=3, wait=10):
    url = URL.format(year=year)

    for attempt in range(attempts):
        try:
            ds = xr.open_dataset(url)
            for month in range(1, 13):
                download_month(ds, year, month, out_dir)
            ds.close()
            return
        except RuntimeError as e:
            print(f"Year {year} attempt {attempt + 1} failed: {e}")
            time.sleep(wait)

    print(f"WARNING: Year {year} failed after {attempts} attempts — skipping")


if __name__ == "__main__":
    overall_start = time.time()

    for year in range(START_YEAR, END_YEAR + 1):
        year_start = time.time()
        print(f"\n=== Processing {year} ===")

        download_year_with_retry(year, OUT_DIR)

        year_elapsed = time.time() - year_start
        print(f"--- {year} completed in {timedelta(seconds=round(year_elapsed))} ---")

    overall_elapsed = time.time() - overall_start
    print(f"\nAll years processed in {timedelta(seconds=round(overall_elapsed))}.")
