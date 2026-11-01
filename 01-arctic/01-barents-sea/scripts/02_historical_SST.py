from src.domain import get_barents_domain
from pathlib import Path
import xarray as xr
import matplotlib.pyplot as plt


url = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.day.mean.1982.nc"
ds = xr.open_dataset(url)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

days_in_month = {
    1:31,
    2:28,
    3:31,
    4:30,
    5:31,
    6:30,
    7:31,
    8:31,
    9:30,
    10:31,
    11:30,
    12:31
}

for month in range(1, 13):
    start = f"1982-{month:02d}-01"
    end = f"1982-{month:02d}-{days_in_month[month]:02d}"

    monthly = get_barents_domain(ds, lat_range=(68,82), lon_range=(10, 70)).sel(
        time=slice(start, end)
    )
    monthly = monthly.load()

    out = PROJECT_ROOT / "data" / "processed" / f"barents_sst_1982_{month:02d}.nc"

    monthly.attrs.pop("_NCProperties", None)
    monthly.to_netcdf(out, engine="h5netcdf")
    
    print(f"Saved {out.name}")
