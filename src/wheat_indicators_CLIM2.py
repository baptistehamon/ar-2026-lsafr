"""Script to compute wheat indicator for CLIM2 approach."""

from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from xclim.indicators import atmos
import xclim.ensembles

from climchangeag.suitability.helpers import frequency_to_year_with_event

CLIM_PATH = Path(r"R:\DATA\EXPLORE2")
OUTPUT_PATH = Path(r'R:\DATA\FRLUSDB\indicators')

clim_models = [
    "CNRM-CERFACS-CNRM-CM5_CNRM-ALADIN63",
    "ICHEC-EC-EARTH_MOHC-HadREM3-GA7-05",
    "MOHC-HadGEM2-ES_CLMcom-CCLM4-8-17",
    "MOHC-HadGEM2-ES_CNRM-ALADIN63"
]
clim_scenarios = ['rcp85']
res = '8km'

def open_clim_data(model, scenario):
    """Open CLIM data for a given model and scenario."""
    fp = [fp for fp in (CLIM_PATH / f'{model}/{scenario}').glob(f'*.nc')]
    return xr.open_mfdataset(fp, combine='by_coords', compat='override')

for m in clim_models:
    for s in clim_scenarios:

        # Open climate data
        hist = open_clim_data(m, 'historical')
        hist_start = hist.time.min().values
        hist_end = hist.time.max().values
        hist_time_yr_freq = pd.date_range(hist_start, hist_end, freq='YS')
        proj = open_clim_data(m, s)
        ds = xr.concat([hist, proj], dim='time')
        del hist, proj

        # # Annual Rainfall Excess
        print('Computing Annual Rainfall Excess', end=' ' * 20 + '\r')
        pr = atmos.precip_accumulation(ds['prtotAdjust'], freq='YS')
        fp = OUTPUT_PATH / f'pr_annual_{m}_{s}_FR{res}.nc'
        pr.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        pr.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pr_annual_{m}_historical_FR{res}.nc')
        del pr

        # Frost Frequency during Growth
        print('Computing Frost Frequency during Growth', end=' ' * 20 + '\r')
        fdm2 = atmos.frost_days(ds['tasminAdjust'], date_bounds=('03-15','05-15'), thresh='-2 degC', freq='YS')
        fdm2 = xr.where(fdm2.isnull(), np.nan, xr.where(fdm2 >= 5, 1, 0))
        fdm2 = frequency_to_year_with_event(fdm2.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'fdm2-yr_0315-0515_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fdm2.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fdm2.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'fdm2-yr_0315-0515_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fdm2

        # Frost Frequency during Winter
        print('Computing Frost Frequency during Winter', end=' ' * 20 + '\r')
        fdm8 = atmos.frost_days(ds['tasminAdjust'], date_bounds=('01-01','03-01'), include_bounds=[True, False], thresh='-8 degC', freq='YS')
        fdm8 = xr.where(fdm8.isnull(), np.nan, xr.where(fdm8 >= 5, 1, 0))
        fdm8 = frequency_to_year_with_event(fdm8.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'fdm8-yr_0101-0301_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fdm8.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fdm8.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'fdm8-yr_0101-0301_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fdm8

        # Growing Degree Days
        print('Computing Growing Degree Days', end=' ' * 20 + '\r')
        gdd0 = atmos.growing_degree_days(ds['tasAdjust'], date_bounds=('03-15','06-15'), thresh='0 degC', freq='YS')
        fp = OUTPUT_PATH / f'gdd0_0315-0615_{m}_{s}_FR{res}.nc'
        gdd0.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        gdd0.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'gdd0_0315-0615_{m}_historical_FR{res}.nc')
        del gdd0

        # Heat Frequency during Flowering
        print('Computing Heat Frequency during Flowering', end=' ' * 20 + '\r')
        hd30 = atmos.tx_days_above(ds['tasmaxAdjust'], date_bounds=('04-29','07-02'), thresh='30 degC', freq='YS')
        hd30 = xr.where(hd30.isnull(), np.nan, xr.where(hd30 >= 5, 1, 0))
        hd30 = frequency_to_year_with_event(hd30.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'hd30-yr_0429-0702_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        hd30.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        hd30.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'hd30-yr_0429-0702_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del hd30, ds
    

# Combine the individual files into a single file
variables = [
    # 'pr_annual',
    'fdm2-yr_0315-0515_yr-in-5yrs',
    'fdm8-yr_0101-0301_yr-in-5yrs',
    # 'fdm10-yr_0101-0301_yr-in-5yrs',
    'gdd0_0315-0615',
    'hd30-yr_0429-0702_yr-in-5yrs'
]

for v in variables:
    for s in ['historical'] + clim_scenarios:
        fp = [fp for fp in OUTPUT_PATH.glob(f'{v}*_{s}_*.nc') if any(m in fp.name for m in clim_models)]
        ds = [xr.open_dataarray(f) for f in fp]
        ds = xclim.ensembles.create_ensemble(ds, realizations=clim_models)
        out_fp = OUTPUT_PATH / f'{v}_{s}_CLIM2_FR{res}.nc'
        ds.to_netcdf(out_fp)
        # remove the individual files
        for f in fp:
            f.unlink()