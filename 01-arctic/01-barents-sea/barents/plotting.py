"""Polar stereographic plotting for the Barents Sea study domain."""

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt

from barents.domain import LAT_MAX, LAT_MIN, LON_MAX, LON_MIN


def plot_barents_map(
    sst,
    ice=None,
    title="Barents Sea SST",
    cmap="RdYlBu_r",
    vmin=-2,
    vmax=8,
    ice_threshold=0.15,
):
    """Plot SST on a north polar stereographic projection, with optional sea-ice edge contour."""
    fig = plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=ccrs.NorthPolarStereo())

    ax.set_extent([LON_MIN, LON_MAX, LAT_MIN, LAT_MAX], crs=ccrs.PlateCarree())

    sst_map = ax.pcolormesh(
        sst.lon,
        sst.lat,
        sst,
        transform=ccrs.PlateCarree(),
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        shading="auto",
    )

    ax.add_feature(cfeature.LAND, facecolor="lightgray", zorder=3)
    ax.coastlines(resolution="50m", linewidth=0.8, zorder=4)

    if ice is not None:
        ice_area = (ice >= ice_threshold).astype(int)
        ax.contour(
            ice.lon,
            ice.lat,
            ice_area,
            levels=[0.5],
            colors="black",
            linewidths=1.5,
            transform=ccrs.PlateCarree(),
            zorder=5,
        )

    gl = ax.gridlines(draw_labels=True, linewidth=0.5, alpha=0.5, linestyle="--")
    gl.top_labels = False
    gl.right_labels = False

    cbar = plt.colorbar(sst_map, ax=ax, orientation="vertical", shrink=0.8, pad=0.05)
    cbar.set_label("Sea surface temperature (°C)")

    plt.title(title, fontsize=16, pad=15)
    plt.show()

    return fig, ax
