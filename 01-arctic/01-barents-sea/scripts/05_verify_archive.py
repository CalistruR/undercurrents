from pathlib import Path
import xarray as xr
import calendar

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

START_YEAR = 1982
END_YEAR = 2025

# ============================================================
# 01 — CHECK FOR CORRECT NUMBER OF FILES
# ============================================================
EXPECTED_FILES = (END_YEAR - START_YEAR + 1) * 12

print("Expected monthly files:", EXPECTED_FILES)

files = sorted(PROCESSED_DIR.glob("barents_sst_*.nc"))

print("Files found:", len(files))

missing_files = []

# ============================================================
# 02 — CHECK FOR CORRECT NUMBER OF MONTHLY FILES
# ============================================================
for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):
        expected_file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        if not expected_file.exists():
            missing_files.append(expected_file.name)

if missing_files:
    print("\nMissing files:")
    for name in missing_files:
        print(name)
else:
    print("\nNo monthly files are missing.")

# ============================================================
# 03 — CHECK FOR CORRECT NUMBER OF DAYS
# ============================================================
wrong_day_counts = []

for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):

        file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        with xr.open_dataset(file) as ds:
            actual_days = ds.sizes["time"]

        expected_days = calendar.monthrange(year, month)[1]

        if actual_days != expected_days:
            wrong_day_counts.append(
                (year, month, expected_days, actual_days)
            )

if wrong_day_counts:
    print("\nFiles with incorrect number of days:")

    for year, month, expected, actual in wrong_day_counts:
        print(
            f"{year}-{month:02d}: "
            f"expected {expected}, found {actual}"
        )
else:
    print("\nAll monthly files contain the correct number of days.")

# ============================================================
# 04 — CHECK FOR CORRECT TIME RANGES
# ============================================================
wrong_time_ranges = []

for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):

        file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        expected_days = calendar.monthrange(year, month)[1]

        expected_start = f"{year}-{month:02d}-01"
        expected_end = f"{year}-{month:02d}-{expected_days:02d}"

        with xr.open_dataset(file) as ds:
            actual_start = str(ds.time.values[0])[:10]
            actual_end = str(ds.time.values[-1])[:10]

        if actual_start != expected_start or actual_end != expected_end:
            wrong_time_ranges.append(
                (
                    year,
                    month,
                    expected_start,
                    actual_start,
                    expected_end,
                    actual_end,
                )
            )

if wrong_time_ranges:
    print("\nFiles with incorrect time ranges:")

    for (
        year,
        month,
        expected_start,
        actual_start,
        expected_end,
        actual_end,
    ) in wrong_time_ranges:
        print(
            f"{year}-{month:02d}: "
            f"expected {expected_start} to {expected_end}, "
            f"found {actual_start} to {actual_end}"
        )
else:
    print("\nAll monthly files have the correct time ranges.")

# ============================================================
# 05 — CHECK FOR ALIGNED COORDINATES
# ============================================================
grid_problems = []

reference_file = PROCESSED_DIR / "barents_sst_1982_01.nc"

with xr.open_dataset(reference_file) as ds:
    reference_lat = ds.lat.values.copy()
    reference_lon = ds.lon.values.copy()

for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):

        file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        with xr.open_dataset(file) as ds:

            same_lat = (ds.lat.values == reference_lat).all()
            same_lon = (ds.lon.values == reference_lon).all()

        if not same_lat or not same_lon:
            grid_problems.append((year, month))

if grid_problems:
    print("\nFiles with inconsistent spatial grids:")

    for year, month in grid_problems:
        print(f"{year}-{month:02d}")

else:
    print("\nAll monthly files use the same spatial grid.")

# ============================================================
# 06 — CATCHING POTENTIAL DATA RED FLAGS
# ============================================================
sst_problems = []

for year in range(START_YEAR, END_YEAR + 1):
    for month in range(1, 13):

        file = PROCESSED_DIR / f"barents_sst_{year}_{month:02d}.nc"

        with xr.open_dataset(file) as ds:

            if "sst" not in ds:
                sst_problems.append(
                    (year, month, "missing sst variable")
                )
                continue

            sst = ds["sst"]

            if sst.isnull().all():
                sst_problems.append(
                    (year, month, "all SST values are NaN")
                )
                continue

            sst_min = float(sst.min(skipna=True))
            sst_max = float(sst.max(skipna=True))

            if sst_min < -5 or sst_max > 35:
                sst_problems.append(
                    (
                        year,
                        month,
                        f"suspicious range: {sst_min:.2f} to {sst_max:.2f} °C",
                    )
                )

if sst_problems:
    print("\nPotential SST problems:")

    for year, month, problem in sst_problems:
        print(f"{year}-{month:02d}: {problem}")

else:
    print("\nAll SST files passed the sanity check.")
