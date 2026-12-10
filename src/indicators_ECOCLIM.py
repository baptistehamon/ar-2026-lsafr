"""Script to compute wheat indicator for ECOCLIM approach."""

from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from xclim.indicators import atmos
from xclim.core.calendar import doy_to_days_since, days_since_to_doy
import xclim.ensembles

import pynar.phenology as pn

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

def open_clim_data(model, scenario, vars = None, **kwargs):
    """Open CLIM data for a given model and scenario."""
    fp = [fp for fp in (CLIM_PATH / f'{model}/{scenario}').glob(f'*.nc')]
    if vars:
        fp = [f for f in fp if any(s in f.name for s in vars)]
    return xr.open_mfdataset(fp, combine='by_coords', compat='override', **kwargs)

m = clim_models[0]
s = clim_scenarios[0]
# PHENOLOGY
for m in clim_models:
    for s in clim_scenarios:

        # Open climate data
        hist = open_clim_data(m, 'historical', vars=['tasAdjust'])
        hist_start = hist.time.min().values
        hist_end = hist.time.max().values
        hist_time_yr_freq = pd.date_range(hist_start, hist_end, freq='YS-OCT')
        proj = open_clim_data(m, s, vars=['tasAdjust'])
        ds = xr.concat([hist, proj], dim='time').chunk({'time': xr.groupers.TimeResampler('YS-OCT')})
        del hist, proj

        crop_params = {
            "sensiphot": 0,
            "phobase": 6.3,
            "phosat": 20,
            "optimum_temp": 6.5,
            "thermal_sensi": 10,
            "vern_mindays": 7,
            "vern_ndays": 51,
            "tmin_thresh": 0,
            "tmax_thresh": 25,
            "tstop_thresh": 100
        }

        s1 = pn.phenological_stage(
            tas=ds['tasAdjust'],
            thresh=120,
            params=crop_params,
            is_photoperiod=False,
            is_vernalisation=False,
            start_cycle_doy=288,
            freq='YS-OCT',
        )
        s1.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage1_{m}_historical_FR{res}.nc')
        s1.drop_sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage1_{m}_{s}_FR{res}.nc')

        s2 = pn.phenological_stage(
            tas=ds['tasAdjust'],
            thresh=250,
            params=crop_params,
            is_photoperiod=True,
            is_vernalisation=True,
            start_cycle_doy=288,
            from_doy=s1,
            freq='YS-OCT'
        )
        s2.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage2_{m}_historical_FR{res}.nc')
        s2.drop_sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage2_{m}_{s}_FR{res}.nc')

        s3 = pn.phenological_stage(
            tas=ds['tasAdjust'],
            thresh=300,
            params=crop_params,
            is_photoperiod=True,
            is_vernalisation=True,
            start_cycle_doy=288,
            from_doy=s2,
            freq='YS-OCT'
        )
        s3.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage3_{m}_historical_FR{res}.nc')
        s3.drop_sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage3_{m}_{s}_FR{res}.nc')

        s4 = pn.phenological_stage(
            tas=ds['tasAdjust'],
            thresh=185,
            params=crop_params,
            is_photoperiod=True,
            is_vernalisation=True,
            start_cycle_doy=288,
            from_doy=s3,
            freq='YS-OCT'
        )
        s4.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage4_{m}_historical_FR{res}.nc')
        s4.drop_sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage4_{m}_{s}_FR{res}.nc')

        s5 = pn.phenological_stage(
            tas=ds['tasAdjust'],
            thresh=700,
            params=crop_params,
            is_photoperiod=False,
            is_vernalisation=False,
            start_cycle_doy=288,
            from_doy=s4,
            freq='YS-OCT'
        )
        s5.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage5_{m}_historical_FR{res}.nc')
        s5.drop_sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pheno/wheatLateEarly_stage5_{m}_{s}_FR{res}.nc')


def open_pheno(model, scenario) -> dict[str, xr.DataArray]:
    ds = {}
    for s in range(1, 6):
        hist = xr.open_dataarray(OUTPUT_PATH / f'pheno/wheatLateEarly_stage{s}_{model}_historical_FR{res}.nc')
        proj = xr.open_dataarray(OUTPUT_PATH / f'pheno/wheatLateEarly_stage{s}_{model}_{scenario}_FR{res}.nc')
        ds[f's{s}'] = xr.concat([hist, proj], dim='time')
    return ds

# INDICATORS
for m in clim_models:
    for s in clim_scenarios:

        # Open climate data
        hist = open_clim_data(m, 'historical')
        hist_start = hist.time.min().values
        hist_end = hist.time.max().values
        hist_time_yr_freq = pd.date_range(hist_start, hist_end, freq='YS-OCT')
        proj = open_clim_data(m, s)
        ds = xr.concat([hist, proj], dim='time')
        del hist, proj

        # Open phenology data
        stages = open_pheno(m, s)

        # # # Annual Rainfall Excess
        # print('Computing Annual Rainfall Excess', end=' ' * 20 + '\r')
        # pr = atmos.precip_accumulation(ds['prtotAdjust'], freq='YS')
        # fp = OUTPUT_PATH / f'pr_annual_{m}_{s}_FR{res}.nc'
        # pr.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        # pr.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'pr_annual_{m}_historical_FR{res}.nc')
        # del pr

        # Frost Frequency during Winter
        print('Computing Frost Frequency during Winter', end=' ' * 20 + '\r')
        fdm8 = atmos.frost_days(ds['tasminAdjust'], doy_bounds=(stages['s1'], stages['s2']), include_bounds=[True, False], thresh='-8 degC', freq='YS-OCT')
        fdm8 = fdm8.where(stages['s5'].notnull()) # NaN for cell not reaching s5 (maturity)
        fdm8 = xr.where(fdm8.isnull(), np.nan, xr.where(fdm8 >= 5, 1, 0))
        fdm8 = frequency_to_year_with_event(fdm8.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'wheatLateEarly_fdm8-yr_stage1-stage2_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fdm8.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fdm8.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'wheatLateEarly_fdm8-yr_stage1-stage2_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fdm8

        # Frost Frequency during Growth
        print('Computing Frost Frequency during Growth', end=' ' * 20 + '\r')
        fdm2 = atmos.frost_days(ds['tasminAdjust'], doy_bounds=(stages['s2'], stages['s3']), include_bounds=[True, False], thresh='-2 degC', freq='YS-OCT')
        fdm2 = fdm2.where(stages['s5'].notnull())  # NaN for cell not reaching s5 (maturity)
        fdm2 = xr.where(fdm2.isnull(), np.nan, xr.where(fdm2 >= 5, 1, 0))
        fdm2 = frequency_to_year_with_event(fdm2.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'wheatLateEarly_fdm2-yr_stage2-stage3_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        fdm2.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        fdm2.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'wheatLateEarly_fdm2-yr_stage2-stage3_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del fdm2

        # # Growing Degree Days
        # print('Computing Growing Degree Days', end=' ' * 20 + '\r')
        # gdd0 = atmos.growing_degree_days(ds['tasAdjust'], date_bounds=('03-15','06-15'), thresh='0 degC', freq='YS')
        # fp = OUTPUT_PATH / f'gdd0_0315-0615_{m}_{s}_FR{res}.nc'
        # gdd0.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        # gdd0.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'gdd0_0315-0615_{m}_historical_FR{res}.nc')
        # del gdd0

        # Heat Frequency during Flowering
        print('Computing Heat Frequency during Flowering', end=' ' * 20 + '\r')
        hd30_start = days_since_to_doy(doy_to_days_since(stages['s4']) - 30)
        hd30_end = days_since_to_doy(doy_to_days_since(stages['s4']) + 30)
        hd30 = atmos.tx_days_above(ds['tasmaxAdjust'], doy_bounds=(hd30_start, hd30_end), thresh='30 degC', freq='YS-OCT')
        hd30 = hd30.where(stages['s5'].notnull())  # NaN for cell not reaching s5 (maturity)
        hd30 = xr.where(hd30.isnull(), np.nan, xr.where(hd30 >= 5, 1, 0))
        hd30 = frequency_to_year_with_event(hd30.chunk({'time': -1}), n=5)
        fp = OUTPUT_PATH / f'wheatLateEarly_hd30-yr_30stage4-stage430_yr-in-5yrs_{m}_{s}_FR{res}.nc'
        hd30.drop_sel(time=hist_time_yr_freq).to_netcdf(fp)
        hd30.sel(time=hist_time_yr_freq).to_netcdf(OUTPUT_PATH / f'wheatLateEarly_hd30-yr_30stage4-stage430_yr-in-5yrs_{m}_historical_FR{res}.nc')
        del hd30, ds, stages


# Combine the individual files into a single file
variables = [
    # 'pr_annual',
    'wheatLateEarly_fdm2-yr_stage2-stage3_yr-in-5yrs',
    'wheatLateEarly_fdm8-yr_stage1-stage2_yr-in-5yrs',
    # 'gdd0_0315-0615',
    'wheatLateEarly_hd30-yr_30stage4-stage430_yr-in-5yrs'
]

for v in variables:
    for s in ['historical'] + clim_scenarios:
        fp = [fp for fp in OUTPUT_PATH.glob(f'{v}*_{s}_*.nc') if any(m in fp.name for m in clim_models)]
        ds = [xr.open_dataarray(f) for f in fp]
        ds = xclim.ensembles.create_ensemble(ds, realizations=clim_models)
        out_fp = OUTPUT_PATH / f'{v}_{s}_ECOCLIM_FR{res}.nc'
        ds.to_netcdf(out_fp)
        # remove the individual files
        for f in fp:
            f.unlink()
