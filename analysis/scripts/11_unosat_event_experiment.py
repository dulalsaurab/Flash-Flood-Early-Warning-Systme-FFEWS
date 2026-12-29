"""Exploratory UNOSAT comparison, not an operational or validated flood model.

Inputs: public AWS Copernicus 2021 GLO-30 tiles and UNOSAT product 3983
in data/raw; saved GloFAS daily discharge. Outputs are kept under data/raw so
published figures are not replaced. See report for timing and water-class caveats.
"""
import csv
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from pyproj import Geod
from pysheds.grid import Grid
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
OUT = RAW / 'unosat_event_experiment'
OUT.mkdir(parents=True, exist_ok=True)
tiles = [RAW/'copernicus_aws'/f'N{n}_E087.tif' for n in (26,27)]
zip_path = (RAW/'unosat_3983'/'FL20240928NPL_SHP.zip').resolve()
sources = [rasterio.open(p) for p in tiles]
data, transform = merge(sources, bounds=(87,26.7,87.4,27.0), nodata=-9999)
profile = sources[0].profile.copy()
for src in sources: src.close()
profile.update(driver='GTiff', height=data.shape[1], width=data.shape[2], transform=transform, nodata=-9999, count=1, compress='deflate')
dem_path = OUT/'copernicus_aws_2021_study_area.tif'
with rasterio.open(dem_path,'w',**profile) as dst: dst.write(data)
print('DEM', dem_path, 'shape',data.shape,'transform',transform,flush=True)
grid=Grid.from_raster(str(dem_path)); dem=grid.read_raster(str(dem_path))
print('conditioning...',flush=True)
inflated=grid.resolve_flats(grid.fill_depressions(grid.fill_pits(dem)))
fdir=grid.flowdir(inflated); acc=grid.accumulation(fdir); streams=acc>1000
hand=grid.compute_hand(fdir,inflated,streams)
with open(ROOT/'data/processed/discharge_daily.csv',newline='') as f:
    rows={r['date']:float(r['discharge_m3s']) for r in csv.DictReader(f)}
q=rows['2024-09-27']; depth=0.3*q**0.3
hand_array=np.asarray(hand); valid=np.isfinite(hand_array)&(np.asarray(dem)!=-9999)
predicted=(hand_array<=depth)&valid
model_profile=profile.copy();model_profile.update(dtype='uint8',nodata=255)
with rasterio.open(OUT/'modeled_2024_09_27_exploratory.tif','w',**model_profile) as dst:
    dst.write(np.where(valid,predicted,255).astype('uint8'),1)
def layer(name):
    inner=f'FL20240928NPL_SHP/S1_20240927_{name}_Koshi_Madhesh.shp'
    return gpd.read_file(f'/vsizip/{zip_path}/{inner}').to_crs('EPSG:4326')
area=layer('AnalysisExtent'); flood=layer('FloodExtent')
shape=hand_array.shape
observed_area=rasterize(((geom,1) for geom in area.geometry),out_shape=shape,transform=transform,fill=0,dtype='uint8').astype(bool)
observed=rasterize(((geom,1) for geom in flood.geometry),out_shape=shape,transform=transform,fill=0,dtype='uint8').astype(bool)
mask=observed_area & valid
# WGS84 ellipsoidal cell areas, by row, for this north-up geographic grid.
geod=Geod(ellps='WGS84');dx=transform.a;dy=transform.e;x0=transform.c
weights=np.empty(shape[0])
for i in range(shape[0]):
    y=transform.f+dy*i
    ar,_=geod.polygon_area_perimeter([x0,x0+dx,x0+dx,x0],[y,y,y+dy,y+dy]);weights[i]=abs(ar)/1e6

def area_km2(mask): return float((mask.sum(axis=1)*weights).sum())
tp=mask & observed & predicted;fp=mask & ~observed & predicted;fn=mask & observed & ~predicted;tn=mask & ~observed & ~predicted
summary={'source':'AWS Copernicus GLO-30 2021 release; UNOSAT 3983','satellite_time_utc':'2024-09-27T00:11:00Z','glofas_daily_date':'2024-09-27','glofas_daily_m3s':q,'uniform_depth_m':depth,'stream_threshold_cells':1000,'dem_transform':list(transform)[:6],'shape':list(shape),'comparison_domain_km2':area_km2(mask),'observed_new_water_km2':area_km2(mask&observed),'modeled_water_km2':area_km2(mask&predicted),'intersection_km2':area_km2(tp),'modeled_only_km2':area_km2(fp),'observed_only_km2':area_km2(fn),'neither_km2':area_km2(tn),'limitations':'Exploratory only: UNOSAT maps new/increased water; model includes channel/permanent water. 00:11 UTC snapshot vs daily model mean; uniform uncalibrated depth; AWS DEM release and crop may differ from original. No field validation or fair permanent-water mask.'}
# Regenerate the original method's T=100 scenario independently; the AWS
# 2021 release and grid origin are not proven identical to the original DEM.
with open(ROOT/'outputs/ffa_return_period_table.csv',newline='') as f:
    q100=next(float(r['gumbel_discharge_m3s']) for r in csv.DictReader(f) if float(r['return_period_years'])==100)
mask100=(hand_array<=0.3*q100**0.3)&valid
with rasterio.open(OUT/'modeled_T100_exploratory.tif','w',**model_profile) as dst:
    dst.write(np.where(valid,mask100,255).astype('uint8'),1)
summary['regenerated_T100']={'q_m3s':q100,'depth_m':0.3*q100**0.3,'inundated_cells':int(mask100.sum()),'ellipsoidal_area_km2':area_km2(mask100),'nominal_area_30m_km2':int(mask100.sum())*0.0009,'note':'New AWS DEM and crop; not verified identical to original paper raster.'}
# Sensitivity only: previous day is NOT UNOSAT's June reference image.
# This isolates additional HAND cells relative to a modelled 26 Sept baseline.
base_q=rows['2024-09-26']; baseline=(hand_array<=0.3*base_q**0.3)&valid
additional=predicted & ~baseline
stp=mask & observed & additional; sfp=mask & ~observed & additional; sfn=mask & observed & ~additional
summary['previous_day_baseline_sensitivity']={'baseline_daily_m3s':base_q,'baseline_depth_m':0.3*base_q**0.3,'modeled_additional_water_km2':area_km2(mask&additional),'intersection_km2':area_km2(stp),'modeled_only_km2':area_km2(sfp),'observed_only_km2':area_km2(sfn),'note':'Sensitivity only, NOT satellite reference baseline: UNOSAT compares against a different historical water reference. Daily means do not match satellite overpass.'}
summary['intersection_over_union_descriptive']=summary['intersection_km2']/(summary['intersection_km2']+summary['modeled_only_km2']+summary['observed_only_km2'])
# A proxy for baseline water: JRC June 2024 Landsat monthly history. It is
# not UNOSAT's Sentinel-1 reference of 11 June, and zero means unobserved.
jrc_path=RAW/'jrc_gsw'/'june_2024_80E_30N.tif'
if jrc_path.exists():
    jrc=np.zeros(shape,dtype='uint8')
    with rasterio.open(jrc_path) as src:
        reproject(source=rasterio.band(src,1), destination=jrc,
                  src_transform=src.transform,src_crs=src.crs,
                  dst_transform=transform,dst_crs='EPSG:4326',
                  resampling=Resampling.nearest)
    known_dry=mask & (jrc==1); known_water=mask & (jrc==2); unknown=mask & (jrc==0)
    june_q=rows['2024-06-11']; june_model=(hand_array<=0.3*june_q**0.3)&valid
    proxy={'reference':'JRC Global Surface Water June 2024 monthly Landsat classification, not the UNOSAT 11 June Sentinel-1 reference',
           'comparison_footprint_km2':area_km2(mask),'known_dry_km2':area_km2(known_dry),
           'known_water_excluded_km2':area_km2(known_water),'unobserved_excluded_km2':area_km2(unknown),
           'reference_day_glofas_m3s':june_q,'scenarios':{},
           'limitations':'Not fully aligned: Landsat monthly classification differs from Sentinel-1 on 11 June, no-observation pixels excluded, daily mean discharge differs from overpass-time conditions, no temporal calibration, UNOSAT product not field validated.'}
    for day in ['2024-09-26','2024-09-27']:
        event_q=rows[day]
        event=(hand_array<=0.3*event_q**0.3)&valid
        incremental=event & ~june_model
        tp=known_dry&observed&incremental;fp=known_dry&~observed&incremental;fn=known_dry&observed&~incremental
        a,b,c=area_km2(tp),area_km2(fp),area_km2(fn)
        proxy['scenarios'][day]={'daily_q_m3s':event_q,'observed_new_km2':area_km2(known_dry&observed),
          'modeled_incremental_km2':area_km2(known_dry&incremental),'intersection_km2':a,
          'model_only_km2':b,'unosat_only_km2':c,'descriptive_iou':a/(a+b+c) if a+b+c else None}
    summary['jrc_june_proxy_sensitivity']=proxy
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
