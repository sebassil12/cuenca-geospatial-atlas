import geopandas as gpd

adm2 = gpd.read_file("/home/sebastian/Documents/Programming/gis_course/cuenca-geospatial-atlas/data/raw/ecu_adm_adm2_2024.shp")

# Filter to Cuenca canton. The name column is likely ADM2_ES or similar —
# check adm2.columns and adm2.head() to find the right column + exact spelling.
cuenca = adm2[adm2["ADM2_ES"].str.contains("Cuenca", case=False, na=False)]

# The canton's true bounding box, straight from the authoritative geometry:
print("Cuenca canton bounds (minx, miny, maxx, maxy):", cuenca.total_bounds)

# Add a buffer (~0.05 degrees, roughly 5 km) for edge safety:
minx, miny, maxx, maxy = cuenca.total_bounds
buf = 0.05
print(f"Padded bbox for download: {minx-buf:.3f}, {miny-buf:.3f}, {maxx+buf:.3f}, {maxy+buf:.3f}")