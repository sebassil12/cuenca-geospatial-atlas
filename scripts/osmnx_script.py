import osmnx as ox
import geopandas as gpd

# Your Cuenca bounding box, same as the DEM and Hansen window (EPSG:4326)
# osmnx wants (left, bottom, right, top) = (min_lon, min_lat, max_lon, max_lat)
bbox = (-79.72, -3.23, -78.80, -2.47)   # adjust to your actual box

# Pull all features tagged as roads within the bbox.
roads = ox.features_from_bbox(bbox, tags={"highway": True})

# Keep only line geometries (roads are LineStrings; OSM also returns
# points/polygons tagged 'highway', e.g. crossings, pedestrian areas)
roads = roads[roads.geom_type.isin(["LineString", "MultiLineString"])].copy()

print("Feature count :", len(roads))
print("CRS           :", roads.crs)
print("Is geographic :", roads.crs.is_geographic)
print("Geometry types:", roads.geom_type.value_counts().to_dict())
print()
print("Road types (the 'highway' tag):")
print(roads["highway"].value_counts().head(15))
print()
print("Total columns (tags!):", len(roads.columns))