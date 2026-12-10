"""Script to compute wheat indicator for CLIM1 approach."""

from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from xclim.indicators import atmos
import xclim.ensembles

from climchangeag.suitability.indicators import hot_spell_frequency_indexing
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

        # Annual Rainfall Excess
        print('Computing Annual Rainfall Excess', end=' ' * 20 + '\r')
        pr = atmos.precip_accumulation(ds['prtotAdjust'], freq='YS')
        fp = OUTPUT_PATH / f'pr_annual_{m}_{s}_FR{res}.nc'
        pr.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        pr.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pr_annual_{m}_historical_FR{res}.nc')
        del pr

        # Frost Frequency during Growth
        print('Computing Frost Frequency during Growth', end=' ' * 20 + '\r')
        fd0 = atmos.frost_days(ds['tasminAdjust'], date_bounds=('03-15','05-15'), thresh='0 degC', freq='YS')
        fd0 = frequency_to_year_with_event(fd0.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'fd0-yr_0315-0515_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fd0.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fd0.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'fd0-yr_0315-0515_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fd0

        # Frost Frequency during Winter
        print('Computing Frost Frequency during Winter', end=' ' * 20 + '\r')
        fdm10 = atmos.frost_days(ds['tasminAdjust'], date_bounds=('01-01','03-01'), include_bounds=[True, False], thresh='-10 degC', freq='YS')
        fdm10 = frequency_to_year_with_event(fdm10.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'fdm10-yr_0101-0301_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fdm10.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fdm10.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'fdm10-yr_0101-0301_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fdm10

        # Growing Degree Days
        print('Computing Growing Degree Days', end=' ' * 20 + '\r')
        gdd0 = atmos.growing_degree_days(ds['tasAdjust'], date_bounds=('03-15','06-15'), thresh='0 degC', freq='YS')
        fp = OUTPUT_PATH / f'gdd0_0315-0615_{m}_{s}_FR{res}.nc'
        gdd0.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        gdd0.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'gdd0_0315-0615_{m}_historical_FR{res}.nc')
        del gdd0

        # Heat Frequency during Flowering
        print('Computing Heat Frequency during Flowering', end=' ' * 20 + '\r')
        # date bounds : 05-01 to 06-30 but extend by (window - 1) days to prevent ongoing hot spells issues
        hs25 = hot_spell_frequency_indexing(ds['tasmaxAdjust'], date_bounds=('04-29','07-02'), thresh='25 degC', window=3, freq='YS')
        hs25 = frequency_to_year_with_event(hs25.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'hs25-yr_0429-0702_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        hs25.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        hs25.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'hs25-yr_0429-0702_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del hs25, ds


# Combine the individual files into a single file
variables = [
    'pr_annual',
    'fd0-yr_0315-0515_yr-in-5yrs',
    'fdm10-yr_0101-0301_yr-in-5yrs',
    'gdd0_0315-0615',
    'hs25-yr_0429-0702_yr-in-5yrs'
]

for v in variables:
    for s in ['historical'] + clim_scenarios:
        fp = [fp for fp in OUTPUT_PATH.glob(f'{v}*_{s}_*.nc') if any(m in fp.name for m in clim_models)]
        ds = [xr.open_dataarray(f) for f in fp]
        # ds[1] = ds[1].assign_coords(lat=ds[0].lat, lon=ds[0].lon) # ICHEC-EC-EARTH_MOHC-HadREM3-GA7-05 doesn't have lat/lon coords
        ds = xclim.ensembles.create_ensemble(ds, realizations=clim_models)
        out_fp = OUTPUT_PATH / f'{v}_{s}_CLIM1_FR{res}.nc'
        ds.to_netcdf(out_fp)
        # remove the individual files
        for f in fp:
            f.unlink()
