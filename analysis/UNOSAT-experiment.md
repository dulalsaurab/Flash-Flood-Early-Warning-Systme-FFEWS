# Exploratory UNOSAT comparison

This is an exploratory diagnostic, not a validated event hindcast or a replacement for the manuscript's existing return-period maps. The T=100 analysis used the paper's uniform-depth HAND method with a newly acquired DEM; it did not recover the original terrain file. The existing paper figures and result tables were not overwritten.

## Inputs and provenance

- Copernicus GLO-30 2021 release, public AWS COG tiles N26/E087 and N27/E087. Source: https://copernicus-dem-30m.s3.amazonaws.com/readme.html. The cropped WGS84 DEM is 1,080 × 1,440 cells at one arc-second, bounds 87.0–87.4°E, 26.7–27.0°N. Original OpenTopography DEM version and transform are not known; these new tiles must not be claimed to reproduce the original raster exactly.
- UNOSAT product 3983: https://unosat.org/products/3983. Shapefile retrieved from https://unosat.org/static/unosat_filesystem/3983/FL20240928NPL_SHP.zip; licensed as stated by its publisher. The spatial comparison uses the supplied analysis-footprint and FloodExtent polygons, not the total regional area on the map. UNOSAT describes this as new/increased water, not yet field-validated, and notes possible radar under-detection over built-up and vegetated areas. The published map identifies a Sentinel-1 reference-water image from 11 June 2024.
- GloFAS daily series already in `data/processed/discharge_daily.csv`: 5,143.4 m³/s on 27 September 2024. UNOSAT Sentinel-1 image was acquired 27 September at 00:11 UTC. The daily model value is not an overpass-time instantaneous measurement; daily time conventions have not been reconciled.
- Inputs SHA-256: N26/E087 `343945642a6767515958fc140730383b9796b7d867a749ba67648f2d3285259e`; N27/E087 `66e9fb86f48e82b4d4338a130fcc170e282814f5f454ad1f6c0de88ea2fdc6a4`; UNOSAT ZIP `3453de7934252cdcbd8c3609cda82078b41410b3104e64c90236c90ac7343079`.

## Reproduction

Place the two GeoTIFF tiles as `data/raw/copernicus_aws/N26_E087.tif` and `N27_E087.tif`, and the UNOSAT ZIP as `data/raw/unosat_3983/FL20240928NPL_SHP.zip`. Obtain the tiles from the official AWS paths shown in the AWS readme (2021 release). Install `requirements-validation.txt`, then run `python scripts/11_unosat_event_experiment.py` from `analysis/`. The study-area DEM, event and T=100 maps, and summary go to `data/raw/unosat_event_experiment/`, which is ignored by Git. A snapshot of the summary is in `outputs/unosat_event_exploratory_summary.json`.

## Interpretation

Area is calculated using WGS84 ellipsoidal cell areas by row. The regenerated T=100 scenario contains 337,272 cells, or 286.78 km²; this differs from the 337,588 cells in the original paper's run. Thus it supports the earlier scale-of-area concern, but does not establish the original map's exact area.

Within the intersection of the model-valid mask and UNOSAT analysis extent (1,158.26 km²), UNOSAT's new-water polygons cover 6.09 km². The model labels 243.85 km² as water and intersects 5.02 km² of UNOSAT's polygons. These are **unlike classes**: the model includes baseline/channel water whereas UNOSAT excludes reference water. A previous-day modeled-depth subtraction is provided only as a sensitivity experiment, not as a valid substitute for UNOSAT's 11 June reference water. Nor do daily model means match the satellite acquisition instant. Consequently the reported descriptive overlap is not a defensible accuracy or validation score.

To evaluate event performance, align the spatial and temporal domains, classify permanent/reference water consistently, address UNOSAT's detection gaps, model an event-specific stage/discharge and account for uncertainty, ideally with an independent reference or field observations. GloFAS-based output and the uniform, uncalibrated hydraulic-geometry depth remain major limitations. Avoid presenting the exploratory overlaps as validated flood hazard or operational guidance.

## June reference-water proxy and timing sensitivity

JRC Global Surface Water V1.5 monthly history for June 2024 (`80E_30N`, 0 = unobserved, 1 = no water, 2 = water) is available at https://global-surface-water.appspot.com/download. The tile is expected at `data/raw/jrc_gsw/june_2024_80E_30N.tif`. The script nearest-neighbour samples it onto the study grid and retains only pixels marked observed dry, excluding proxy water and unobserved pixels. This Landsat monthly class is not UNOSAT's Sentinel-1 11 June reference mask; cloud and observation gaps can bias the subset. It is used only to assess sensitivity.

The JRC proxy marks 590.88 km² of the 1,158.26 km² overlap as dry, 1.01 km² as water and 566.37 km² as unobserved. The retained dry pixels cover only 0.192 km² (3.2%) of UNOSAT's 6.086 km² mapped new water, so they are highly selective. The modeled June baseline uses the 11 June GloFAS daily value (1,491.2 m³/s). Using 26 and 27 September daily values (2,497.8 and 5,143.4 m³/s), respectively, the incremental model and UNOSAT intersect on 0.0102 and 0.0195 km² in that subset. These are exploratory overlaps, not validated accuracy; do not generalize them to the event or treat either daily value as overpass-time discharge.

JRC June 2024 tile SHA-256: `6a97d1314b6bb61fdd19ccfcfe16a3ec1eac795888685eb7c109499b21411387`.

## Follow-up: June Sentinel-1 and near-overpass stage

UNOSAT product 3983's public shapefile ZIP and geodatabase were inspected. Both contain flood-extent and analysis-extent layers; neither exposes a separate reference-water layer. A matching-date June Sentinel-1 RTC VV scene was found in the Microsoft Planetary Computer catalogue: `S1A_IW_GRDH_1SDV_20240611T001200_20240611T001225_054268_0699E0_rtc`, descending relative orbit 121. A September 27 RTC scene over the study area is also available on relative orbit 121: `S1A_IW_GRDH_1SDV_20240927T001159_20240927T001224_055843_06D317_rtc`. Study-area VV crops were downloaded under `data/raw/sentinel1_rtc/`; see `outputs/unosat_reference_investigation.json` for checksums. These are terrain-corrected imagery, not UNOSAT's classified reference mask. Reconstructing an equivalent mask requires the original classification method, ancillary exclusions, scene/processing metadata and independent checks; thresholding alone would produce an unverified proxy. The STAC scene times are scene-centre times and are not asserted to equal the overpass time at every pixel.

BIPAD station 58 (DHM station 695, Chatara) returned a stage reading of 2.768 m at 06:00 Nepal time on 27 September 2024, four minutes after UNOSAT's stated 05:56 local acquisition; the next closest returned reading was 2.781 m at 05:40. These are water levels, not discharge. A temporally appropriate station rating curve and datum are needed to derive flow; none has been verified. The API ignored tested date-filter parameters and returned paginated records in an order that can shift, so the retrieved subset should not be treated as proof of a complete archive. Detailed records are stored locally under the ignored `data/raw/unosat_event_experiment/` directory.
