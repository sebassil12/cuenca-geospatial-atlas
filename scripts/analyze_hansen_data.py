import rasterio
from rasterio.windows import from_bounds

# Your Cuenca bounding box (same one from the DEM), in EPSG:4326:
# (left, bottom, right, top) = (min_lon, min_lat, max_lon, max_lat)
minx, miny, maxx, maxy = -79.72, -3.23, -78.80, -2.47   # adjust to your actual box

path = "data/raw/Hansen_GFC-2024-v1.12_lossyear_00N_080W.tif"

with rasterio.open(path) as src:
    print("CRS       :", src.crs)          # <- from inside the file
    print("Transform :", src.transform)    # <- the 'tape'
    print("Full size :", src.width, "x", src.height, "pixels")  # ~40000 x 40000!

    # Convert the lon/lat AOI into a pixel window using the transform:
    window = from_bounds(minx, miny, maxx, maxy, transform=src.transform)
    print("Window    :", window)

    # Read ONLY that window into memory — not the 1.6-billion-pixel whole:
    loss = src.read(1, window=window)
    win_transform = src.window_transform(window)   # transform for the clipped piece

print("Clipped shape :", loss.shape)        # small — just Cuenca
print("Unique values :", sorted(set(loss.flatten().tolist()))[:30])