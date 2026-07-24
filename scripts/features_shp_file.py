import geopandas as gpd

adm3 = gpd.read_file("/home/sebastian/Documents/GIS/ecu_adm_2024/ecu_adm_adm3_2024.shp")

print("Feature count:", len(adm3))
print ("crs:", adm3.crs)
print ("is geographic:", adm3.crs.is_geographic)