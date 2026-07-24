import rasterio
import numpy as np

path = "data/raw/rasters_SRTMGL1/srtm_cuenca.tif"

with rasterio.open(path) as src:
    print("=== 1. CRS — degrees or meters? ===")
    print("CRS          :", src.crs)
    print("Is geographic:", src.crs.is_geographic)
    print()
    print("=== 2. The affine transform (the 'tape') ===")
    print(src.transform)
    print("Pixel size   :", src.transform.a, "x", abs(src.transform.e), "degrees")
    print()
    print("=== 3. Grid dimensions ===")
    print("Width x Height:", src.width, "x", src.height, "pixels")
    print("Band count    :", src.count)
    print("Dtype         :", src.dtypes[0])
    print()
    print("=== 4. NoData flag ===")
    print("NoData value  :", src.nodata)
    print()
    print("=== 5. Elevation sanity check ===")
    band = src.read(1)                      # read band 1 into a NumPy array
    valid = band[band != src.nodata] if src.nodata is not None else band
    print("Min elevation :", float(valid.min()), "m")
    print("Max elevation :", float(valid.max()), "m")
    print("Mean elevation:", float(valid.mean()), "m")
    print("Bounds        :", src.bounds)

with rasterio.open(path) as src:
    band = src.read(1).astype("float32")
    band[band == src.nodata] = np.nan   # mask official NoData

    valid = band[~np.isnan(band)]
    print("How many cells are below 0 m? :", int((valid < 0).sum()))
    print("How many below 100 m?         :", int((valid < 100).sum()))
    print("Total valid cells             :", valid.size)
    print("The lowest handful of values  :", np.sort(valid)[:15])
    # Where is the minimum located? (row, col -> lon/lat)
    flat_idx = np.nanargmin(band)
    row, col = np.unravel_index(flat_idx, band.shape)
    lon, lat = src.xy(row, col)
    print(f"Lowest pixel at row {row}, col {col} -> lon {lon:.4f}, lat {lat:.4f}")