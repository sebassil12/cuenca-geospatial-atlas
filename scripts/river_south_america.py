import geopandas as gpd

rivers = gpd.read_file("data/raw/HydroRIVERS_v10_sa_shp/HydroRIVERS_v10_sa_shp")

print("Feature count :", len(rivers))          # whole of South America — expect a LOT
print("CRS           :", rivers.crs)
print("Is geographic :", rivers.crs.is_geographic)
print("Geometry type :", rivers.geom_type.iloc[0])
print()
print("Columns (the topology attributes!):")
print(list(rivers.columns))
print()
print(rivers.head(3))