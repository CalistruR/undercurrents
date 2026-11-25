from pathlib import Path

import xarray as xr

PROJECT_ROOT = Path(__file__).resolve().parents[1]
processed_dir = PROJECT_ROOT / "data" / "processed"

feb = xr.open_dataset(processed_dir / "barents_sst_1982_02.nc")
jul = xr.open_dataset(processed_dir / "barents_sst_1982_07.nc")

print("Feb time steps:", feb.sizes["time"])
print("Jul time steps:", jul.sizes["time"])

print("Feb time range:", feb.time.values[0], "to", feb.time.values[-1])
print("Jul time range:", jul.time.values[0], "to", jul.time.values[-1])

print("Feb lat range:", feb.lat.values.min(), feb.lat.values.max())
print("Feb lon range:", feb.lon.values.min(), feb.lon.values.max())

print("\nDataset version:", feb.attrs.get("version"))
print("Dataset title:", feb.attrs.get("title"))
print("Dataset source:", feb.attrs.get("source"))
