"""
Milestone 2 — Full historical download (archive)

Downloads daily NOAA OISST (PSL high-resolution files) for the archive box
defined in barents/domain.py, month by month to avoid OPeNDAP failures.

Variables: sst, icec (sea-ice concentration), err (SST uncertainty).
Output:    data/archive/<variable>/<variable><year><month>.nc

Files that already exist are skipped, so the script can be stopped and
started again at any time.

Safe first run (one variable, one year):
    python scripts/04_all_years.py --variables sst --start 1982 --end 1982
Full run (all variables, all years):
    python scripts/04_all_years.py
"""

import argparse
import calendar
import sys
import time
from datetime import timedelta

import xarray as xr

from barents.archive import (
    ARCHIVE_DIR,
    BASE_URL,
    END_YEAR,
    START_YEAR,
    VARIABLES,
    archive_file,
)
from barents.domain import (
    ARCHIVE_LAT_MAX,
    ARCHIVE_LAT_MIN,
    ARCHIVE_LON_MAX,
    ARCHIVE_LON_MIN,
    get_archive_box,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Download the OISST archive.")
    parser.add_argument(
        "--variables", nargs="+", choices=list(VARIABLES), default=list(VARIABLES)
    )
    parser.add_argument("--start", type=int, default=START_YEAR)
    parser.add_argument("--end", type=int, default=END_YEAR)
    return parser.parse_args()


def download_month(ds, variable, year, month):
    out_file = archive_file(variable, year, month)

    if out_file.exists():
        print(f"Skipping {out_file.name} (already exists)")
        return

    if variable not in ds:
        raise KeyError(
            f"'{variable}' not found in the remote file. "
            f"Variables found: {list(ds.data_vars)}"
        )

    days = calendar.monthrange(year, month)[1]
    start = f"{year}-{month:02d}-01"
    end = f"{year}-{month:02d}-{days:02d}"

    monthly = get_archive_box(ds[[variable]]).sel(time=slice(start, end))
    monthly = monthly.load()

    if monthly.sizes["time"] != days:
        raise ValueError(
            f"{variable} {year}-{month:02d}: got {monthly.sizes['time']} days, "
            f"expected {days}"
        )

    monthly.attrs.pop("_NCProperties", None)
    monthly.attrs["archive_box"] = (
        f"lat {ARCHIVE_LAT_MIN}-{ARCHIVE_LAT_MAX}, "
        f"lon {ARCHIVE_LON_MIN}-{ARCHIVE_LON_MAX}"
    )

    # Write to a temporary name first, so an interrupted run never leaves a
    # half-written file that would be skipped as "already exists" next time.
    out_file.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = out_file.with_name(out_file.name + ".tmp")
    monthly.to_netcdf(tmp_file, engine="h5netcdf")
    tmp_file.replace(out_file)

    print(f"Saved {out_file.name}")


def download_year_with_retry(variable, year, attempts=3, wait=10):
    url = BASE_URL.format(prefix=VARIABLES[variable], year=year)

    for attempt in range(1, attempts + 1):
        try:
            with xr.open_dataset(url) as ds:
                for month in range(1, 13):
                    download_month(ds, variable, year, month)
            return True
        except (RuntimeError, OSError) as e:
            print(f"{variable} {year} attempt {attempt} failed: {e}")
            time.sleep(wait)

    print(f"WARNING: {variable} {year} failed after {attempts} attempts")
    return False


if __name__ == "__main__":
    args = parse_args()
    overall_start = time.time()
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    failed = []

    for variable in args.variables:
        for year in range(args.start, args.end + 1):
            year_start = time.time()
            print(f"\n=== {variable} {year} ===")

            if not download_year_with_retry(variable, year):
                failed.append((variable, year))

            elapsed = timedelta(seconds=round(time.time() - year_start))
            print(f"--- {variable} {year} finished in {elapsed} ---")

    total = timedelta(seconds=round(time.time() - overall_start))
    print(f"\nFinished in {total}.")

    if failed:
        print("\nThese could not be downloaded. Run the script again to retry:")
        for variable, year in failed:
            print(f"  {variable} {year}")
        sys.exit(1)