LAT_MIN=68
LAT_MAX=82
LON_MIN=15
LON_MAX=60

def get_barents_domain(ds, lat_range=(68, 82), lon_range=(10, 70)):
    return ds.sel(
        lat=slice(*lat_range),
        lon=slice(*lon_range)
    )