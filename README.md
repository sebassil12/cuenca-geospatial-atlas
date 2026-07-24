# Cuenca Geospatial Atlas

A reference geospatial atlas of the Cuenca region (Azuay, Ecuador), compositing
five canonical layers — administrative boundaries, elevation, rivers, forest
cover change, and roads — into a single, coordinate-aligned, analysis-ready
dataset.

This repository is the foundation of a GeoAI project on deforestation detection.
The clipped and reprojected layers produced here serve as the canonical Area of
Interest (AOI) for all subsequent phases.

---

## Project Structure

```
cuenca-geospatial-atlas/
├── data/
│   ├── raw/          # original source downloads (gitignored)
│   └── processed/    # reprojected + clipped outputs (gitignored)
├── notebooks/
│   └── atlas.ipynb   # end-to-end analysis: load → reproject → clip → overlay
├── scripts/          # data acquisition and analysis scripts
├── maps/             # exported QGIS map composition (PDF)
├── environment.yml
├── .gitignore
└── README.md
```

**Why the data directories are gitignored.** Neither directory is committed, but
for different reasons:

- `data/raw/` holds large binary source files that are reproducible from an
  **external** source. The repository ships the *recipe* to fetch them (see Data
  Sources below), not the bytes themselves. Committing multi-hundred-megabyte
  rasters would permanently bloat the Git history, since binaries cannot be
  diffed and every version is stored in full.
- `data/processed/` holds deterministic build artifacts reproducible from an
  **internal** source — rerunning the notebook regenerates them exactly.

The governing principle: **commit code and recipes, never what can be
regenerated.**

---

## Data Sources

All five layers are distributed in **EPSG:4326 (WGS84 geographic)** and are
reprojected to **EPSG:32717 (UTM Zone 17S)** for all measurement operations.

### 1. Administrative boundaries — COD-AB (INEC)

| | |
|---|---|
| **Source** | Ecuador COD-AB subnational administrative boundaries, sourced from INEC (Instituto Nacional de Estadística y Censos), distributed via HDX |
| **Format** | Shapefile (vector polygons) |
| **Native CRS** | EPSG:4326 |
| **Level used** | ADM3 (parroquias / parishes) — 1,042 features |
| **License** | Permissive open license; commercial use permitted |

Administrative hierarchy: ADM0 (country) → ADM1 (province, *Azuay*) → ADM2
(canton, *Cuenca*) → ADM3 (parish) → ADM4. ADM3 is used because the forest-loss
spatial join is computed per parish. ADM4 is present but its name fields are not
yet populated and it is unsuitable for name-based work.

**Chosen over GADM.** GADM is a common global alternative but restricts
commercial use; COD-AB is both the official national source and permissively
licensed, preserving the option to commercialise downstream work. Selecting the
commercially-safe source *before* building on it avoids an expensive migration
later.

**Documented caveats (from the publisher).** The source notes a feature-count
mismatch between ADM3 boundaries and national population tables, and small
topological errors (minor gaps/overlaps along shared borders) that prevented
automated production of a lines layer. Authoritative does not mean flawless.

**Verification note.** Published documentation variously cites ~1,040 and 1,044
ADM3 features; the actual loaded file contains **1,042**. Counts are always
verified against the file, never the documentation.

### 2. Elevation — SRTM GL1 (30 m)

| | |
|---|---|
| **Source** | Shuttle Radar Topography Mission (SRTM) GL1, obtained via OpenTopography |
| **Format** | GeoTIFF (single-band raster) |
| **Native CRS** | EPSG:4326 |
| **Resolution** | 1 arc-second (1/3600°) ≈ 30 m |
| **Extent** | 3,323 × 2,722 px; dtype `int16`; NoData `-32768` |
| **Elevation range** | −18 m to 4,534 m (bounding box), mean 2,339 m |
| **License** | Open; attribution requested |

Acquired by bounding-box request (server-side subsetting) rather than as a
pre-cut tile, yielding GeoTIFF directly. The bounding box was derived from the
ADM2 canton geometry plus a ~0.05° buffer for edge safety.

**Data-quality note.** The bounding box minimum of −18 m was investigated rather
than assumed erroneous: 13,656 cells fall below 0 m, smoothly graded and
clustered in the north-west corner near the tile edge. This is real
Pacific-slope terrain captured by the padded bounding box, not a defect. It is
therefore **clipped** (out of scope) rather than **cleaned** (defective). The
bounding-box mean of 2,339 m is depressed by this low terrain and is not
representative of the canton; canton-clipped statistics are reported instead.

Newer 30 m global DEMs (Copernicus GLO-30, NASADEM, ALOS World 3D) offer
improved accuracy and void handling. SRTM is retained here as the historical
reference dataset with well-documented characteristics.

### 3. Rivers — HydroRIVERS v1.0 (HydroSHEDS)

| | |
|---|---|
| **Source** | HydroRIVERS v1.0, South America extract (`HydroRIVERS_v10_sa`) |
| **Format** | Shapefile (vector LineStrings) |
| **Native CRS** | EPSG:4326 |
| **Extent** | 1,620,963 reaches (continental; clipped to AOI) |
| **License** | Free for scientific, educational and commercial use **with required attribution** |

Derived from the HydroSHEDS hydrological pipeline applied to SRTM elevation
data: flow direction → flow accumulation (~100 km² upstream threshold) → stream
raster → vectorisation. Rivers and the DEM in this atlas therefore share a
common SRTM lineage, and river lines fall within DEM valleys — an independent
cross-validation that both layers are correctly georeferenced.

Network topology is encoded both explicitly (`NEXT_DOWN`, the downstream reach
ID; `0` = ocean outlet) and implicitly (`DIST_DN_KM`, `DIST_UP_KM`, pre-computed
distances along the network), alongside `ORD_STRA` (Strahler stream order),
`CATCH_SKM`/`UPLAND_SKM` (drainage area) and `DIS_AV_CMS` (mean discharge).

**Required attribution:**

> Lehner, B., Grill G. (2013), Global river hydrography and network routing:
> baseline data and new approaches to study the world's large river systems.
> *Hydrological Processes* 27(15): 2171–2186.

### 4. Forest cover change — Hansen Global Forest Change v1.12

| | |
|---|---|
| **Source** | Hansen/UMD/Google/USGS/NASA Global Forest Change, GFC-2024-v1.12 |
| **Granule** | `00N_080W` (10°×10°, spanning 0°–10°S, 80°W–70°W) |
| **Format** | GeoTIFF (raster), `uint8` |
| **Native CRS** | EPSG:4326 |
| **Resolution** | 1 arc-second ≈ 30 m |
| **Bands used** | `lossyear`, `treecover2000` |
| **License** | CC BY 4.0 — commercial use permitted with attribution |

`lossyear` encodes the year of detected tree-cover loss as the pixel value:
`0` = no loss detected, `1`–`24` = loss in 2001–2024 respectively. **`0` is a
meaningful category, not NoData** — masking it would remove every pixel that
retained forest cover.

Full granules are 40,000 × 40,000 px (~1.6 billion pixels). Only the Cuenca
window (3,040 × 3,680 px, <1% of the granule) is read into memory, using
rasterio windowed reads computed from the raster's affine transform.

**Interpretation caveat — "loss" is not "deforestation."** Hansen loss is a
*biophysical* signal: any stand-replacing disturbance of tree cover. It does not
distinguish clearing of primary forest from commercial plantation harvest, fire,
or landslide. Deforestation is a land-*use* concept. Any model trained on this
layer predicts *disturbance*, and this ambiguity must be stated in results.

**Required attribution:**

> Hansen, M. C., P. V. Potapov, R. Moore, M. Hancher, S. A. Turubanova,
> A. Tyukavina, D. Thau, S. V. Stehman, S. J. Goetz, T. R. Loveland,
> A. Kommareddy, A. Egorov, L. Chini, C. O. Justice, and J. R. G. Townshend
> (2013), High-Resolution Global Maps of 21st-Century Forest Cover Change.
> *Science* 342 (15 November): 850–853.

### 5. Roads — OpenStreetMap via Overpass / osmnx

| | |
|---|---|
| **Source** | OpenStreetMap, queried by bounding box through the Overpass API using `osmnx` |
| **Format** | GeoDataFrame → GeoPackage (vector LineStrings) |
| **Native CRS** | EPSG:4326 |
| **Extent** | 36,586 road features, 204 tag columns |
| **License** | ODbL (Open Database License) — **share-alike** |

Geofabrik does not publish a free shapefile extract for Ecuador (PBF only), so
roads were obtained by server-side bounding-box query rather than by downloading
and cutting a national extract.

**Crowd-sourced data caveat.** OSM coverage reflects contributor activity, not
infrastructure density. In this extract, `residential` (16,097) and `service`
(7,063) dominate while `primary` (559) and `trunk` (353) are rare — urban Cuenca
is mapped in fine detail while rural and páramo areas are sparse. Any use of OSM
road density as a model feature risks encoding *mapping intensity* rather than
real infrastructure. The 204-column attribute table is a folksonomy of
free-form tags, largely sparse, in contrast to the designed schemas of the other
layers.

**Licensing note.** ODbL is the most restrictive license in this atlas. Producing
maps and analyses is unproblematic; redistributing a *derived database* may
trigger share-alike obligations. This is worth confirming before any commercial
distribution.

**Reproducibility note.** OpenStreetMap is continuously edited. This extract is a
dated snapshot; re-running the query at a later date will return different data.

---

## Coordinate Reference Systems: what this project demonstrates

Every source layer arrives in **EPSG:4326** — the universal *shipping* format.
It covers the globe in one consistent system, is what GPS broadcasts, and is
what every tool speaks, which makes it ideal for distribution and display.

It is unsuitable for **measurement**. EPSG:4326 stores position in degrees —
angles, not distances. A degree of longitude spans ~111 km at the equator and
contracts to zero at the poles, and does not equal a degree of latitude at most
locations. Computing area in this system multiplies unequal angular units and
yields meaningless "square degrees."

All measurement in this project is therefore performed in **EPSG:32717
(UTM Zone 17S)**, a projected CRS in metres, where a pixel corresponds to a
constant ground area and area/length calculations are trustworthy.

**Two distinctions this project makes explicit:**

1. **Alignment is not measurement.** Layers sharing a CRS overlay correctly on
   screen regardless of whether that CRS can measure. Visual alignment is not
   evidence that computed areas are valid.
2. **Vector reprojection is lossless; raster reprojection is not.** Reprojecting
   vectors recomputes exact coordinates. Reprojecting a raster must fit old
   pixels onto a new grid that rarely aligns, requiring **resampling** — an
   approximation. This informs when and how rasters are reprojected.

---

## Reproducing this work

1. Create the environment: `conda env create -f environment.yml`
2. Fetch the raw layers into `data/raw/` following the Data Sources section
   above. Source URLs and access requirements change over time; treat the
   descriptions above as the authoritative recipe rather than any hard-coded
   link.
3. Run `notebooks/atlas.ipynb` end to end. All contents of `data/processed/`
   are regenerated by this notebook.

---

## License and attribution

Code in this repository is released under the MIT License. Data layers remain
under their respective licenses as documented above; the HydroRIVERS, Hansen,
and OpenStreetMap attributions are required when redistributing derived work.
