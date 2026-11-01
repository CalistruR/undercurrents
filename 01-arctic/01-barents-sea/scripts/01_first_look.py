"""
Milestone 1 — First Look

Explore one day of NOAA OISST v2.1 over the Barents Sea
to understand the dataset before building the historical analysis.

Date: 1 January 2024
Study domain: 68–80°N, 15–60°E
"""

# ============================================================
# 01 — IMPORTS
# ============================================================
from pathlib import Path

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature


# ============================================================
# 02 — LOAD AND INSPECT OISST
# ============================================================

# OISST was initially accessed remotely through NOAA's THREDDS/OPeNDAP service.
# During development, the server returned DAP/HTTP 503 errors,
# making repeated remote access unreliable.
#
# For reproducibility, this first-look analysis therefore uses a local
# copy of the original NOAA OISST NetCDF file downloaded from the
# NCEI direct data archive. Raw data are excluded from Git.

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FIGURES_DIR = (
    PROJECT_ROOT
    / "figures"
    / "milestone_01_first_look"
)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

OISST_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "oisst-avhrr-v02r01.20240101.nc"
)

ds = xr.open_dataset(OISST_FILE)

print(ds)

print("\nSST metadata:")
print(ds["sst"].attrs)


# ============================================================
# 03 — GLOBAL SST: FIRST LOOK
# ============================================================

global_sst = ds["sst"].isel(time=0, zlev=0)

print("\nGlobal SST:")
print("Minimum:", global_sst.min().item(), "°C")
print("Maximum:", global_sst.max().item(), "°C")

global_sst.plot(
    cmap="RdBu_r",
    vmin=-5,
    vmax=30,
    cbar_kwargs={
        "label": "Sea surface temperature (°C)"
    },
)

plt.title("Global SST — 1 January 2024")
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.savefig(
    FIGURES_DIR / "global_sst_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 04 — DEFINE THE BARENTS SEA STUDY DOMAIN
# ============================================================

LAT_MIN = 68
LAT_MAX = 80
LON_MIN = 15
LON_MAX = 60

barents = ds.isel(time=0, zlev=0).sel(
    lat=slice(LAT_MIN, LAT_MAX),
    lon=slice(LON_MIN, LON_MAX),
)

barents_sst = barents["sst"]
barents_anom = barents["anom"]
barents_err = barents["err"]
barents_ice = barents["ice"]

print("\nBarents Sea study domain:")
print("Shape:", barents_sst.shape)

print(
    "Latitude:",
    barents_sst.lat.min().item(),
    "to",
    barents_sst.lat.max().item(),
)

print(
    "Longitude:",
    barents_sst.lon.min().item(),
    "to",
    barents_sst.lon.max().item(),
)

print("\nBarents Sea SST:")
print("Minimum:", barents_sst.min().item(), "°C")
print("Maximum:", barents_sst.max().item(), "°C")

barents_sst.plot(
    cmap="RdBu_r",
    vmin=-2,
    vmax=10,
    cbar_kwargs={
        "label": "Sea surface temperature (°C)"
    },
)

plt.title("Barents Sea SST — 1 January 2024")
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.savefig(
    FIGURES_DIR / "barents_sst_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 05 — UNDERSTAND MISSING SST VALUES
# ============================================================

total_cells = barents_sst.size
missing_sst_cells = barents_sst.isnull().sum().item()
valid_sst_cells = barents_sst.notnull().sum().item()

missing_sst_percentage = (
    100 * missing_sst_cells / total_cells
)

print("\nSST coverage in the Barents Sea study domain:")
print("Total grid cells:", total_cells)
print("Valid SST cells:", valid_sst_cells)
print("Missing SST cells:", missing_sst_cells)
print(
    "Missing percentage:",
    round(missing_sst_percentage, 2),
    "%",
)

# Map the missing-data pattern so it can later be compared
# with coastlines and the other OISST variables.

missing_sst = barents_sst.isnull()

missing_sst.astype(int).plot(
    levels=[-0.5, 0.5, 1.5],
    cbar_kwargs={
        "ticks": [0, 1],
        "label": "SST availability",
    },
)

plt.title(
    "Missing SST values — Barents Sea study domain"
)
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.savefig(
    FIGURES_DIR / "barents_missing_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 06 — INVESTIGATE SEA ICE
# ============================================================

print("\nSea-ice metadata:")
print(barents_ice.attrs)

print("\nSea-ice concentration:")
print("Minimum:", barents_ice.min().item())
print("Maximum:", barents_ice.max().item())

valid_ice_cells = (
    barents_ice.notnull().sum().item()
)

missing_ice_cells = (
    barents_ice.isnull().sum().item()
)

print("Total grid cells:", barents_ice.size)
print("Valid ice cells:", valid_ice_cells)
print("Missing ice cells:", missing_ice_cells)

valid_ice_values = barents_ice.values[
    ~np.isnan(barents_ice.values)
]

print("\nLowest sea-ice concentration values:")
print(
    np.unique(valid_ice_values)[:10]
)

barents_ice.plot(
    cbar_kwargs={
        "label": "Sea-ice concentration"
    },
)

plt.title(
    "Sea-ice concentration — Barents Sea study domain"
)
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.savefig(
    FIGURES_DIR / "barents_sea_ice_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# Compare the SST and sea-ice data masks.

sst_valid_mask = barents_sst.notnull()

sst_valid_cells = (
    sst_valid_mask.sum().item()
)

sst_valid_with_ice = (
    sst_valid_mask
    & barents_ice.notnull()
).sum().item()

sst_valid_without_ice = (
    sst_valid_mask
    & barents_ice.isnull()
).sum().item()

print("\nComparison of SST and sea-ice coverage:")
print("Valid SST cells:", sst_valid_cells)
print(
    "Valid SST cells with ice data:",
    sst_valid_with_ice,
)
print(
    "Valid SST cells without ice data:",
    sst_valid_without_ice,
)

# The sea-ice field has a different missing-data pattern
# from SST. Their relationship is investigated below.


# ============================================================
# 07 — INVESTIGATE THE -1.8°C SST FLOOR
# ============================================================

min_sst = barents_sst.min().item()

cold_mask = (
    barents_sst == min_sst
)

n_cold_cells = (
    cold_mask.sum().item()
)

print("\nColdest SST cells:")
print("Minimum SST:", min_sst, "°C")
print(
    "Number of cells at minimum SST:",
    n_cold_cells,
)

ice_at_cold = (
    barents_ice.where(cold_mask)
)

cold_cells_with_ice = (
    ice_at_cold.notnull().sum().item()
)

print(
    "Cold cells with ice data:",
    cold_cells_with_ice,
)

print(
    "Minimum ice concentration at cold cells:",
    ice_at_cold.min().item(),
)

print(
    "Maximum ice concentration at cold cells:",
    ice_at_cold.max().item(),
)

cold_ice_values = ice_at_cold.values

cold_ice_values = cold_ice_values[
    ~np.isnan(cold_ice_values)
]

n_cold_with_ice = len(
    cold_ice_values
)

n_at_or_above_35 = (
    cold_ice_values >= 0.35
).sum()

n_below_35 = (
    cold_ice_values < 0.35
).sum()

percent_at_or_above_35 = (
    100
    * n_at_or_above_35
    / n_cold_with_ice
)

print("\nIce concentration at minimum-SST cells:")
print(
    "Cold cells with ice data:",
    n_cold_with_ice,
)

print(
    "Ice concentration >= 35%:",
    n_at_or_above_35,
)

print(
    "Ice concentration < 35%:",
    n_below_35,
)

print(
    "Percentage >= 35%:",
    round(percent_at_or_above_35, 2),
    "%",
)

# Examine the full relationship between SST
# and sea-ice concentration.

valid_sst_ice = (
    barents_sst.notnull()
    & barents_ice.notnull()
)

sst_values = (
    barents_sst
    .where(valid_sst_ice)
    .values
    .flatten()
)

ice_values = (
    barents_ice
    .where(valid_sst_ice)
    .values
    .flatten()
)

keep = (
    ~np.isnan(sst_values)
    & ~np.isnan(ice_values)
)

sst_values = sst_values[keep]
ice_values = ice_values[keep]

plt.figure(figsize=(8, 5))

plt.scatter(
    ice_values * 100,
    sst_values,
    s=10,
    alpha=0.4,
)

plt.axvline(
    35,
    linestyle="--",
    label="35% sea ice",
)

plt.axhline(
    min_sst,
    linestyle="--",
    label=f"Minimum SST ({min_sst:.1f} °C)",
)

plt.xlabel("Sea-ice concentration (%)")
plt.ylabel("Sea surface temperature (°C)")
plt.title(
    "SST vs sea-ice concentration — "
    "Barents Sea, 1 January 2024"
)
plt.legend()

plt.savefig(
    FIGURES_DIR / "barents_vs_sea_ice_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 08 — INVESTIGATE SST UNCERTAINTY
# ============================================================

print("\nSST error metadata:")
print(barents_err.attrs)

print("\nSST uncertainty statistics:")
print(
    "Minimum:",
    barents_err.min().item(),
    "°C",
)
print(
    "Maximum:",
    barents_err.max().item(),
    "°C",
)
print(
    "Mean:",
    barents_err.mean().item(),
    "°C",
)
print(
    "Median:",
    barents_err.median().item(),
    "°C",
)
print(
    "Missing cells:",
    barents_err.isnull().sum().item(),
)

barents_err.plot(
    cmap="viridis",
    vmin=barents_err.min().item(),
    vmax=barents_err.max().item(),
    cbar_kwargs={
        "label": (
            "Estimated SST error "
            "standard deviation (°C)"
        )
    },
)

plt.title(
    "Estimated SST uncertainty — "
    "Barents Sea, 1 January 2024"
)

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.savefig(
    FIGURES_DIR / "barents_sst_uncertainty_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# Compare SST uncertainty with sea-ice concentration
# to see whether larger ice concentrations correspond
# to larger estimated SST errors.

valid_err_ice = (
    barents_err.notnull()
    & barents_ice.notnull()
)

err_values = (
    barents_err
    .where(valid_err_ice)
    .values
    .flatten()
)

ice_values = (
    barents_ice
    .where(valid_err_ice)
    .values
    .flatten()
)

keep = (
    ~np.isnan(err_values)
    & ~np.isnan(ice_values)
)

err_values = err_values[keep]
ice_values = ice_values[keep]

plt.figure(figsize=(8, 5))

plt.scatter(
    ice_values * 100,
    err_values,
    s=10,
    alpha=0.4,
)

plt.xlabel("Sea-ice concentration (%)")
plt.ylabel(
    "Estimated SST error "
    "standard deviation (°C)"
)
plt.title(
    "SST uncertainty vs sea-ice concentration — "
    "Barents Sea, 1 January 2024"
)
plt.savefig(
    FIGURES_DIR / "barents_uncertainty_vs_sea_ice_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# 09 — INVESTIGATE SST ANOMALY
# ============================================================

print("\nSST anomaly metadata:")
print(barents_anom.attrs)

print("\nSST anomaly statistics:")
print(
    "Minimum:",
    barents_anom.min().item(),
    "°C",
)
print(
    "Maximum:",
    barents_anom.max().item(),
    "°C",
)
print(
    "Mean:",
    barents_anom.mean().item(),
    "°C",
)
print(
    "Median:",
    barents_anom.median().item(),
    "°C",
)
print(
    "Missing cells:",
    barents_anom.isnull().sum().item(),
)

barents_anom.plot(
    cmap="RdBu_r",
    center=0,
    cbar_kwargs={
        "label": "SST anomaly (°C)"
    },
)

plt.title(
    "SST anomaly — Barents Sea, 1 January 2024"
)
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.savefig(
    FIGURES_DIR / "barents_sst_anomaly_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# OISST v2.1 anomaly reference:
#
# anomaly = daily SST - 1971–2000 SST climatology
#
# Therefore:
#
# climatology = daily SST - anomaly

barents_clim = (
    barents_sst - barents_anom
)

print("\nImplied SST climatology:")
print(
    "Minimum:",
    barents_clim.min().item(),
    "°C",
)
print(
    "Maximum:",
    barents_clim.max().item(),
    "°C",
)
print(
    "Mean:",
    barents_clim.mean().item(),
    "°C",
)


# ============================================================
# 10 — FINAL CONSISTENCY CHECKS
# ============================================================

print("\nFinal consistency checks:")

variables = {
    "SST": barents_sst,
    "Anomaly": barents_anom,
    "Error": barents_err,
    "Ice": barents_ice,
}

for name, data in variables.items():
    print(
        f"{name:8s} | "
        f"shape={data.shape} | "
        f"missing={data.isnull().sum().item()}"
    )

same_lat_grid = (
    barents_sst.lat.equals(barents_anom.lat)
    and barents_sst.lat.equals(barents_err.lat)
    and barents_sst.lat.equals(barents_ice.lat)
)

same_lon_grid = (
    barents_sst.lon.equals(barents_anom.lon)
    and barents_sst.lon.equals(barents_err.lon)
    and barents_sst.lon.equals(barents_ice.lon)
)

same_shape = all(
    data.shape == barents_sst.shape
    for data in variables.values()
)

print("\nGrid alignment:")
print("Same shape:", same_shape)
print(
    "Same latitude coordinates:",
    same_lat_grid,
)
print(
    "Same longitude coordinates:",
    same_lon_grid,
)

print("\nMissing-data comparison:")
print(
    "SST:    ",
    barents_sst.isnull().sum().item(),
)
print(
    "Anomaly:",
    barents_anom.isnull().sum().item(),
)
print(
    "Error:  ",
    barents_err.isnull().sum().item(),
)
print(
    "Ice:    ",
    barents_ice.isnull().sum().item(),
)

sst_anom_same_mask = (
    (
        barents_sst.isnull()
        == barents_anom.isnull()
    )
    .all()
    .item()
)

sst_err_same_mask = (
    (
        barents_sst.isnull()
        == barents_err.isnull()
    )
    .all()
    .item()
)

print("\nMissing-mask alignment:")

print(
    "SST and anomaly masks identical:",
    sst_anom_same_mask,
)

print(
    "SST and error masks identical:",
    sst_err_same_mask,
)


# ============================================================
# 11 — GEOGRAPHIC FIRST-LOOK MAP
# ============================================================

fig = plt.figure(figsize=(10, 8))

ax = plt.axes(
    projection=ccrs.NorthPolarStereo()
)

ax.set_extent(
    [
        LON_MIN,
        LON_MAX,
        LAT_MIN,
        LAT_MAX,
    ],
    crs=ccrs.PlateCarree(),
)

sst_map = ax.pcolormesh(
    barents_sst.lon,
    barents_sst.lat,
    barents_sst,
    transform=ccrs.PlateCarree(),
    cmap="RdYlBu_r",
    vmin=-2,
    vmax=8,
    shading="auto",
)

ax.add_feature(
    cfeature.LAND,
    facecolor="lightgray",
    zorder=3,
)

ax.coastlines(
    resolution="50m",
    linewidth=0.8,
    zorder=4,
)

# Define the sea-ice area using the 15% concentration threshold.
# 1 = sea-ice concentration >= 15%
# 0 = sea-ice concentration < 15% or missing
ice_area = (barents_ice >= 0.15).astype(int)

# Draw the boundary between the ice-covered and non-ice-covered cells.
# The 0.5 level is the midpoint between the binary values 0 and 1;
# it is NOT a sea-ice concentration.
ice_edge = ax.contour(
    barents_ice.lon,
    barents_ice.lat,
    ice_area,
    levels=[0.5],
    colors="black",
    linewidths=1.5,
    transform=ccrs.PlateCarree(),
    zorder=5,
)

gl = ax.gridlines(
    draw_labels=True,
    linewidth=0.5,
    alpha=0.5,
    linestyle="--",
)

gl.top_labels = False
gl.right_labels = False

cbar = plt.colorbar(
    sst_map,
    ax=ax,
    orientation="vertical",
    shrink=0.8,
    pad=0.05,
)

cbar.set_label(
    "Sea surface temperature (°C)"
)

plt.title(
    "Barents Sea SST — 1 January 2024",
    fontsize=16,
    pad=15,
)

plt.savefig(
    FIGURES_DIR / "barents_polar_sst_map_2024_01_01.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
