"""Redraw the rainfall/discharge figure from the saved monthly summary.

This presentation-only step does not download data or recompute correlations.
Run from any directory: python analysis/scripts/06b_plot_saved_rainfall_discharge.py
"""
import csv
import datetime as dt
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'outputs' / 'rainfall_discharge_monthly.csv'
with SOURCE.open(newline='') as handle:
    rows = list(csv.DictReader(handle))

dates = [dt.date(int(row['year']), int(row['month']), 1) for row in rows]
rain = [float(row['rainfall_mm']) for row in rows]
discharge = [float(row['discharge_mean_m3s']) for row in rows]
fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
axes[0].bar(dates, rain, width=20, color='tab:blue', label='Study-area mean rainfall (IMERG)')
axes[0].set_ylabel('Rainfall (mm/month)')
axes[0].legend(loc='upper right')
axes[1].plot(dates, discharge, color='tab:orange', label='Monthly-mean discharge (GloFAS)')
axes[1].set_ylabel('Discharge (m$^3$/s)')
axes[1].set_xlabel('Date')
axes[1].legend(loc='upper right')
axes[1].xaxis.set_major_locator(mdates.YearLocator(4))
axes[1].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.suptitle('Study-area rainfall and Chatara-point discharge')
fig.tight_layout()
for target in [ROOT / 'outputs' / 'rainfall_discharge_comparison_plot.png',
               ROOT.parent / 'paper' / 'figures' / 'rainfall_discharge_comparison_plot.png']:
    fig.savefig(target, dpi=150)
    print(f'Wrote {target}')
plt.close(fig)
