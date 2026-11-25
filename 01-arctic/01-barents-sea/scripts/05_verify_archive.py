"""
Milestone 2 — Verify the downloaded archive

For every monthly file in data/archive/ this checks that:
  1. the file exists and contains the expected variable
  2. it has the right number of days and the right first and last date
  3. its grid (lat/lon) is identical to the reference grid (first sst file)
  4. the values are not all missing and stay inside a plausible range

It also checks that the grid lies inside the archive box from barents/domain.py,
and reports the largest sea-ice value so you can see its units.

Nothing stops at the first problem: all problems are collected and listed at
the end. The exit code is 1 if anything is wrong.

Safe first check (after the one-year test download):
    python scripts/05_verify_archive.py --variables sst --start 1982 --end 1982
"""

import argparse
import calendar
import sys

import numpy as np
import xarray as xr

from barents.archive import END_YEAR, START_YEAR, VARIABLES, archive_file
from barents.domain import (
    ARCHIVE_LAT_MAX,
    ARCHIVE_LAT_MIN,
    ARCHIVE_LON_MAX,
    ARCHIVE_LON_MIN,
)

# Plausible value limits per variable (a wide net, only to catch broken files).
VALUE_LIMITS = {
    "sst": (-5.0, 35.0),
    "icec": (0.0, 100.0),
    "err": (0.0, 10.0),
}


def parse_args():
    parser = argparse.ArgumentParser(description="Verify the OISST archive.")
    parser.add_argument(
        "--variables", nargs="+", choices=list(VARIABLES), default=list(VARIABLES)
    )
    parser.add_argument("--start", type=int, default=START_YEAR)
    parser.add_argument("--end", type=int, default=END_YEAR)
    return parser.parse_args()


def check_file(variable, year, month, reference):
    """Check one file. Returns (problems, lat, lon, value_max)."""
    path = archive_file(variable, year, month)

    if not path.exists():
        return ["missing file"], None, None, None

    problems = []

    with xr.open_dataset(path) as ds:
        if variable not in ds:
            return [f"variable '{variable}' is missing"], None, None, None

        days = calendar.monthrange(year, month)[1]
        n_days = ds.sizes["time"]
        if n_days != days:
            problems.append(f"{n_days} days, expected {days}")

        first = str(ds.time.values[0])[:10]
        last = str(ds.time.values[-1])[:10]
        expected_first = f"{year}-{month:02d}-01"
        expected_last = f"{year}-{month:02d}-{days:02d}"
        if first != expected_first or last != expected_last:
            problems.append(
                f"dates {first} to {last}, expected {expected_first} to {expected_last}"
            )

        lat = ds.lat.values.copy()
        lon = ds.lon.values.copy()
        if reference is not None:
            same_grid = np.array_equal(lat, reference["lat"]) and np.array_equal(
                lon, reference["lon"]
            )
            if not same_grid:
                problems.append("grid differs from the reference grid")

        values = ds[variable]
        value_max = None
        if bool(values.isnull().all()):
            problems.append("all values are missing")
        else:
            vmin = float(values.min(skipna=True))
            value_max = float(values.max(skipna=True))
            low, high = VALUE_LIMITS[variable]
            if vmin < low or value_max > high:
                problems.append(
                    f"values {vmin:.2f} to {value_max:.2f}, expected {low} to {high}"
                )

    return problems, lat, lon, value_max


def main():
    args = parse_args()
    all_problems = []
    largest = {}
    reference = None

    # sst first, so that the reference grid always comes from sst
    variables = sorted(args.variables, key=lambda v: v != "sst")

    for variable in variables:
        n_files = 0
        for year in range(args.start, args.end + 1):
            for month in range(1, 13):
                n_files += 1
                problems, lat, lon, value_max = check_file(
                    variable, year, month, reference
                )

                if reference is None and lat is not None:
                    reference = {"lat": lat, "lon": lon}
                if value_max is not None:
                    largest[variable] = max(largest.get(variable, value_max), value_max)

                for problem in problems:
                    all_problems.append(f"{variable} {year}-{month:02d}: {problem}")

        print(f"Checked {n_files} files for {variable}")

    if reference is not None:
        lat, lon = reference["lat"], reference["lon"]
        print(
            f"\nReference grid: {len(lat)} latitudes x {len(lon)} longitudes "
            f"(lat {lat.min()} to {lat.max()}, lon {lon.min()} to {lon.max()})"
        )
        inside = (
            lat.min() >= ARCHIVE_LAT_MIN
            and lat.max() <= ARCHIVE_LAT_MAX
            and lon.min() >= ARCHIVE_LON_MIN
            and lon.max() <= ARCHIVE_LON_MAX
        )
        if not inside:
            all_problems.append("grid is outside the archive box in barents/domain.py")

    for variable, value in largest.items():
        print(f"Largest {variable} value seen: {value:.3f}")
    if "icec" in largest:
        print("  (for icec: about 1 means a fraction, about 100 means percent)")

    if all_problems:
        print(f"\n{len(all_problems)} problem(s) found:")
        for problem in all_problems:
            print(f"  {problem}")
        sys.exit(1)

    print("\nAll checked files passed.")


if __name__ == "__main__":
    main()
