from pathlib import Path
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
r=Path('analysis');out=Path('paper/submission/figures');plt.rcParams.update({'font.family':'sans-serif','font.size':9,'pdf.fonttype':42,'ps.fonttype':42})
def save(fig,n):
 fig.savefig(out/f'Figure_{n}.pdf',bbox_inches='tight');plt.close(fig)
# 1 Frequency distributions
f=pd.read_csv(r/'outputs/ffa_return_period_table.csv');fig,ax=plt.subplots(figsize=(6,3.8))
for col,label,style,marker in [('gumbel_discharge_m3s','Gumbel','-','o'),('log_pearson3_discharge_m3s','Log-Pearson III','--','s'),('gev_discharge_m3s','GEV',':','^')]:ax.plot(f.return_period_years,f[col],color='black',linestyle=style,marker=marker,markersize=4,label=label)
ax.set_xscale('log');ax.set_xlabel('Return period (years)');ax.set_ylabel('Annual maximum daily discharge (m³/s)');ax.grid(True,which='major',color='.85');ax.legend(frameon=False);fig.tight_layout();save(fig,1)
# 2 Hampachuwar and Chatara
s=pd.read_csv(r/'data/processed/bipad_stage_daily.csv',parse_dates=['date']);s=s[s.station=='hampachuwar_31'].set_index('date').asfreq('D');d=pd.read_csv(r/'data/processed/discharge_daily.csv',parse_dates=['date']);d=d[d.date>='2020-10-01'];fig,(a,b)=plt.subplots(2,1,figsize=(6.6,4.5),sharex=True)
a.plot(d.date,d.discharge_m3s,color='black',lw=.7);a.set_ylabel('Discharge\n(m³/s)');b.plot(s.index,s.water_level_max_m,color='black',lw=.6);b.axhline(11.8,color='.35',ls=':',lw=1,label='Danger level');b.set_ylabel('Daily max.\nstage (m)');b.set_xlabel('Year');b.legend(frameon=False,loc='upper left')
for ax in (a,b):
 for date in ('2024-09-28','2025-10-05'):ax.axvline(pd.Timestamp(date),color='.45',linestyle='--',lw=.8)
 ax.grid(axis='y',color='.88');ax.xaxis.set_major_locator(md.YearLocator());ax.xaxis.set_major_formatter(md.DateFormatter('%Y'))
fig.tight_layout();save(fig,2)
# 3 rainfall
r0=pd.read_csv(r/'outputs/rainfall_discharge_monthly.csv');dates=pd.to_datetime(dict(year=r0.year,month=r0.month,day=1));fig,(a,b)=plt.subplots(2,1,figsize=(6.6,4.4),sharex=True);a.bar(dates,r0.rainfall_mm,width=22,color='.35');a.set_ylabel('Rainfall\n(mm/month)');b.plot(dates,r0.discharge_mean_m3s,color='black',lw=.8);b.set_ylabel('Discharge\n(m³/s)');b.set_xlabel('Year');b.xaxis.set_major_locator(md.YearLocator(5));b.xaxis.set_major_formatter(md.DateFormatter('%Y'));a.grid(axis='y',color='.88');b.grid(axis='y',color='.88');fig.tight_layout();save(fig,3)
# 4 Separate regenerated T=100 scenario.
import numpy as np, rasterio, matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from matplotlib.patches import Patch
p='analysis/data/raw/unosat_event_experiment/'
with rasterio.open(p+'copernicus_aws_2021_study_area.tif') as d:
 z=d.read(1); bounds=d.bounds; z=np.where(z==d.nodata,np.nan,z)
with rasterio.open(p+'modeled_T100_exploratory.tif') as d: water=d.read(1)
shade=LightSource(azdeg=315,altdeg=45).hillshade(np.nan_to_num(z,nan=0),vert_exag=1,dx=28,dy=31)
background=.75+.23*shade
fig,ax=plt.subplots(figsize=(7,5.6),layout='constrained')
ax.imshow(background,cmap='gray',vmin=0,vmax=1,extent=[bounds.left,bounds.right,bounds.bottom,bounds.top],origin='upper',interpolation='nearest')
flood=np.ma.masked_where(water!=1,np.zeros_like(water))
ax.imshow(flood,cmap='gray',vmin=0,vmax=1,extent=[bounds.left,bounds.right,bounds.bottom,bounds.top],origin='upper',interpolation='nearest')
ax.set_xlabel('Longitude (°E)');ax.set_ylabel('Latitude (°N)');ax.set_aspect(1/np.cos(np.deg2rad(26.85)))
ax.legend(handles=[Patch(facecolor='black',label='Modeled inundation')],loc='upper right',framealpha=1,fontsize=9)
ax.tick_params(labelsize=9)
fig.savefig('paper/submission/figures/Figure_4.pdf',dpi=300)

# 5 DEM comparison
x=pd.read_csv(r/'outputs/fabdem_comparison.csv');fig,ax=plt.subplots(figsize=(5.8,3.6));idx=np.arange(len(x));ax.bar(idx-.18,x.copernicus_km2,width=.36,facecolor='white',edgecolor='black',hatch='///',label='Copernicus GLO-30');ax.bar(idx+.18,x.fabdem_km2,width=.36,facecolor='.55',edgecolor='black',label='FABDEM');ax.set_xticks(idx,[str(n) for n in x.return_period_years]);ax.set_xlabel('Return period (years)');ax.set_ylabel('Nominal inundated area (km²)');ax.legend(frameon=False);ax.set_ylim(0,350);ax.grid(axis='y',color='.88');ax.set_axisbelow(True);fig.tight_layout();save(fig,5)
print('Saved 5 submission figure PDFs')
