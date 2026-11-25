"""Where the downloaded OISST archive lives and what it contains.

One place for the paths, the years and the variable names, so that the
download, verification and analysis scripts always agree.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_DIR = PROJECT_ROOT / "data" / "archive"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

START_YEAR = 1982
END_YEAR = 2025

# NOAA PSL high-resolution OISST (0.25 degree, daily), one file per variable and year.
BASE_URL = (
    "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/"
    "{prefix}.{year}.nc"
)

# variable name inside the file -> file prefix on the server
VARIABLES = {
    "sst": "sst.day.mean",    # sea surface temperature (degrees C)
    "icec": "icec.day.mean",  # sea-ice concentration
    "err": "sst.day.err",     # estimated SST uncertainty (degrees C)
}


def archive_file(variable, year, month):
    """Path of one monthly archive file, e.g. data/archive/sst/sst_1982_01.nc."""
    return ARCHIVE_DIR / variable / f"{variable}_{year}_{month:02d}.nc"