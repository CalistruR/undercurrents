LAT_MIN=66.5
LAT_MAX=80
LON_MIN=20
LON_MAX=60

def get_barents_domain(ds):
    return ds.sel(
        lat=slice(LAT_MIN, LAT_MAX),
        lon=slice(LON_MIN, LON_MAX)
    )