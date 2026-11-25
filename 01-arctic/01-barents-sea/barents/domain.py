"""Study areas for the Barents Sea project.

There are two boxes on purpose:

1. ANALYSIS DOMAIN (LAT_MIN ... LON_MAX)
   The Barents Sea itself. Used for every statistic (everything except
   01_first_look, which keeps its own exploratory box).

   Limits follow the IHO definition of the Barents Sea, "Limits of Oceans and
   Seas" (IHO Special Publication 23, 3rd edition 1953, entry 7; NOAA NCEI lists
   the 1986 draft 4th edition). The box is the bounding rectangle of the listed
   limit points, rounded outward to the 0.25 degree OISST grid (approximate).
   Scan of the 1953 text: https://epic2-clone.awi.de/29772/1/IHO1953a.pdf

2. ARCHIVE BOX (ARCHIVE_LAT_MIN ... ARCHIVE_LON_MAX)
   What is downloaded. It is deliberately larger: it contains the analysis
   domain, the wider frame needed for the animation (Norwegian coast, Svalbard,
   Franz Josef Land) and the water upstream of the Barents Sea. Any smaller area
   is cut out of the archive later, so nothing has to be downloaded again.
"""

# Analysis domain (IHO Barents Sea, rounded outward to the 0.25 degree grid)
LAT_MIN = 68.0
LAT_MAX = 81.25
LON_MIN = 16.25
LON_MAX = 68.75

# Archive box (what is downloaded)
ARCHIVE_LAT_MIN = 60.0
ARCHIVE_LAT_MAX = 85.0
ARCHIVE_LON_MIN = 0.0
ARCHIVE_LON_MAX = 80.0


def get_barents_domain(ds):
    """Return the dataset cut to the analysis domain."""
    return ds.sel(
        lat=slice(LAT_MIN, LAT_MAX),
        lon=slice(LON_MIN, LON_MAX),
    )


def get_archive_box(ds):
    """Return the dataset cut to the archive (download) box."""
    return ds.sel(
        lat=slice(ARCHIVE_LAT_MIN, ARCHIVE_LAT_MAX),
        lon=slice(ARCHIVE_LON_MIN, ARCHIVE_LON_MAX),
    )
