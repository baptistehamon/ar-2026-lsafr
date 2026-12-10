"""Script to compute wheat suitability and multi-model mean changes and robustness."""

from pathlib import Path
import pandas as pd
import xarray as xr
from xclim import ensembles as xens

from lsapy import LandSuitabilityAnalysis, SuitabilityCriteria
import lsapy.standardize as std

INDICATORS_PATH = Path(r'R:\DATA\FRLUSDB\indicators')
OUTPUT_PATH = Path(r'R:\DATA\FRLUSDB\Wheat')
FIG_PATH = Path(r'\\file\Usersb$\bha170\Home\My Documents\PROJECTS\PhD\INRAE\FIGs\Wheat')

clim_models = [
    "CNRM-CERFACS-CNRM-CM5_CNRM-ALADIN63",
    "ICHEC-EC-EARTH_MOHC-HadREM3-GA7-05",
    "MOHC-HadGEM2-ES_CLMcom-CCLM4-8-17",
    "MOHC-HadGEM2-ES_CNRM-ALADIN63"
]
clim_scenarios = ['historical', 'rcp85']
clim_res = 'FR8km'
res = clim_res
mtd = 'ECOCLIM' # between 'CLIM1', 'CLIM2' and 'ECOCLIM'

# Get climate indicators paths
if mtd in ['CLIM1']:
    fdm10_fp = list(INDICATORS_PATH.glob(f'fdm10-yr_0101-0301_yr-in-5yrs_*CLIM1*.nc'))
    fd0_fp = list(INDICATORS_PATH.glob(f'fd0-yr_0315-0515_yr-in-5yrs_*CLIM1*.nc'))
    hs25_fp = list(INDICATORS_PATH.glob(f'hs25-yr_0429-0702_yr-in-5yrs_*CLIM1*.nc'))
if mtd in ['CLIM2']:
    fdm8_fp = list(INDICATORS_PATH.glob(f'fdm8-yr_0101-0301_yr-in-5yrs_*CLIM2*.nc'))
    fdm2_fp = list(INDICATORS_PATH.glob(f'fdm2-yr_0315-0515_yr-in-5yrs_*CLIM2*.nc'))
    hd30_fp = list(INDICATORS_PATH.glob(f'hd30-yr_0429-0702_yr-in-5yrs_*CLIM2*.nc'))
if mtd in ['CLIM1', 'CLIM2']:
    gdd0_fp = list(INDICATORS_PATH.glob(f'gdd0_0315-0615_*{mtd}*.nc'))
if mtd in ['ECOCLIM']:
    fdm8_fp = list(INDICATORS_PATH.glob(f'wheatLateEarly_fdm8-yr_stage1-stage2_yr-in-5yrs_*ECOCLIM*.nc'))
    fdm2_fp = list(INDICATORS_PATH.glob(f'wheatLateEarly_fdm2-yr_stage2-stage3_yr-in-5yrs_*ECOCLIM*.nc'))
    hd30_fp = list(INDICATORS_PATH.glob(f'wheatLateEarly_hd30-yr_30stage4-stage430_yr-in-5yrs_*ECOCLIM*.nc'))
if mtd in ['CLIM1', 'CLIM2', 'ECOCLIM']:
    pr_fp = list(INDICATORS_PATH.glob(f'pr_annual_*.nc'))

# ============================================================================= #
# SUITABILITY
# soil indicators
soil_indicators = xr.open_dataset(INDICATORS_PATH / f'safran_soil-indicators.nc')[['rupro', 'pro', 'slope', 'drainage']]

for s in clim_scenarios:
    
    # OPEN INDICATORS
    ind = {'CLIM1': {}, 'CLIM2': {}, 'ECOCLIM': {}}
    if mtd in ['CLIM1', 'CLIM2', 'ECOCLIM']:
        pr = xr.open_dataarray([f for f in pr_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
    if mtd in ['CLIM1', 'CLIM2']:
        gdd0 = xr.open_dataarray([f for f in gdd0_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
    if mtd in ['CLIM1']:
        ind['CLIM1']['ffw'] = xr.open_dataarray([f for f in fdm10_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
        ind['CLIM1']['ffg'] = xr.open_dataarray([f for f in fd0_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
        ind['CLIM1']['hff'] = xr.open_dataarray([f for f in hs25_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
    if mtd in ['CLIM2', 'ECOCLIM']:
        ind[mtd]['ffw'] = xr.open_dataarray([f for f in fdm8_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
        ind[mtd]['ffg'] = xr.open_dataarray([f for f in fdm2_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
        ind[mtd]['hff'] = xr.open_dataarray([f for f in hd30_fp if s in f.name][0]).where(soil_indicators['pro'].notnull())
        if mtd == 'ECOCLIM':
            var_fp = {'ffw': fdm8_fp, 'ffg': fdm2_fp, 'hff': hd30_fp}
            for v in ['ffw', 'ffg', 'hff']:
                if s == 'historical':
                    ind['ECOCLIM'][v] = ind['ECOCLIM'][v].drop_isel(time=-1)
                if s == 'rcp85':
                    hist = xr.open_dataarray([var for var in var_fp[v] if "historical" in var.name][0]).where(soil_indicators['pro'].notnull())
                    hist = hist.isel(time=-1)
                    ind['ECOCLIM'][v] = xr.concat([hist, ind['ECOCLIM'][v]], dim='time')
                ind['ECOCLIM'][v]['time'] = pd.to_datetime(ind['ECOCLIM'][v].time) + pd.DateOffset(months=3)

    # CRITERIA
    ls_criteria = {
        # soil criteria
        'potential_root_depth' : SuitabilityCriteria(
            name = 'potential_root_depth',
            long_name= 'Potential Rooting Depth Suitability',
            weight= 1,
            category= 'soilTerrain',
            indicator= soil_indicators['pro'] / 100,  # convert cm to m
            func= std.vetharaniam2022_eq5,
            fparams={'a': -11.98, 'b': 0.4588}
        ),
        'profile_available_water' : SuitabilityCriteria(
            name = 'profile_available_water',
            long_name= 'Profile Total Available Water Suitability',
            weight= 1,
            category= 'soilTerrain',
            indicator = soil_indicators['rupro'],
            func= std.vetharaniam2022_eq5,
            fparams={'a': -0.6836, 'b': 88.63}
        ),
        'drainage_class' : SuitabilityCriteria(
            name = 'drainage_class',
            long_name= 'Drainage Class Suitability',
            weight= 1,
            category= 'soilTerrain',
            indicator = soil_indicators['drainage'],
            func= std.discrete,
            fparams={"rules": {0: 0, 7: 0, 6: 0.1, 5: 0.5, 4: 0.9, 3: 1, 2: 1, 1: 1}}
        ),
        'slope': SuitabilityCriteria(
            name = 'slope',
            long_name= 'Slope Suitability',
            weight= 2,
            category= 'soilTerrain',
            indicator = soil_indicators['slope'],
            func= std.vetharaniam2022_eq5,
            fparams={'a': 2.956, 'b': 6.917}
        ),
        # climate criteria
        'annual_rainfall_excess': SuitabilityCriteria(
            name = 'annual_rainfall_excess',
            long_name= 'Annual Rainfall Excess Suitability',
            weight= (1 + 4/7) if mtd in ['ECOCLIM'] else 1,
            category= 'climate',
            indicator = pr,
            func= std.vetharaniam2022_eq5,
            fparams={'a': 0.8759, 'b': 1248}
        ),
        'growth_frost_frequency': SuitabilityCriteria(
            name = 'growth_frost_frequency',
            long_name= 'Frost Frequency during Growth Suitability',
            weight= (1 + 4/7) if mtd in ['ECOCLIM'] else 1,
            category= 'climate',
            indicator = ind[mtd]['ffg'],
            func= std.logistic,
            fparams={'a': -5.318, 'b': 2.5}
        ),
        'winter_frost_frequency': SuitabilityCriteria(
            name = 'winter_frost_frequency',
            long_name= 'Frost Frequency during Winter Suitability',
            weight= (1 + 2/7) if mtd in ['ECOCLIM'] else 0.5,
            category= 'climate',
            indicator = ind[mtd]['ffw'],
            func = std.vetharaniam2022_eq5,
            fparams={'a': 8.705, 'b': 2.998}
        ),
        'growing_degree_days': SuitabilityCriteria(
            name = 'growing_degree_days',
            long_name= 'Growing Degree Days Suitability',
            weight= 2,
            category= 'climate',
            indicator = xr.DataArray() if mtd in ['ECOCLIM'] else gdd0,
            func= std.vetharaniam2022_eq5,
            fparams={'a': -1.413, 'b': 801.1}
        ),
        'flowering_heat_frequency': SuitabilityCriteria(
            name = 'flowering_heat_frequency',
            long_name= 'Heat Frequency during Flowering Suitability',
            weight= (1 + 4/7) if mtd in ['ECOCLIM'] else 1,
            category= 'climate',
            indicator = ind[mtd]['hff'],
            func= std.logistic,
            fparams={"a": -2.709, "b": 3.000}
        )
    }
    if mtd in ['ECOCLIM']:
        del ls_criteria['growing_degree_days']

    # LAND SUITABILITY ANALYSIS
    print(f'Running Land Suitability Analysis for {s} with {mtd} method')
    lsa = LandSuitabilityAnalysis(
        land_use='wheat',
        short_name= 'wheat_suitability',
        long_name= 'Wheat Land Suitability',
        description= f"Suitability of Wheat for the '{s}' climate scenario with '{mtd}' methodology.",
        criteria= ls_criteria
    )
    lsa.run(agg_methods='wgmean', by_category=True, inplace=True)

    # SAVE RESULTS
    print(f'Saving results...')
    (OUTPUT_PATH / 'Suitability' / s).mkdir(parents=True, exist_ok=True)
    if mtd == 'CLIM1':
        lsa.data['soilTerrain'].to_netcdf(OUTPUT_PATH / f'Suitability/{s}/Wheat_SoilTerrain-Suitability_{s}_{res}.nc') # same for all methods
        lsa.data[lsa.criteria_by_category['soilTerrain']].to_netcdf(OUTPUT_PATH / f'Suitability/{s}/Wheat_SoilTerrain-Criteria-Suitability_{s}_{res}.nc')
    if mtd in ['CLIM1', 'CLIM2']:
        wheat = "Wheat"
    else :
        wheat = "WheatLateEarly"
    for r in lsa.data['realization'].values:
        r_data = lsa.data.sel(realization=r)
        r_data[lsa.criteria_by_category['climate']].to_netcdf(OUTPUT_PATH / f'Suitability/{s}/{wheat}_Climate-Criteria-Indicators-Suitability_{s}_{r}_{mtd}_{res}.nc')
        r_data['climate'].to_netcdf(OUTPUT_PATH / f'Suitability/{s}/{wheat}_Climate-Suitability_{s}_{r}_{mtd}_{res}.nc')
        r_data['suitability'].to_netcdf(OUTPUT_PATH / f'Suitability/{s}/{wheat}_Suitability_{s}_{r}_{mtd}_{res}.nc')

# ============================================================================= #
# Multi-Model Mean Changes and Robustness

methods = ["CLIM1", "CLIM2", "ECOCLIM"]

def period_mmm_change_robustness(data: xr.DataArray, delta_method="absolute") -> xr.Dataset:
    """
    Compute multi-model mean, future changes and associated robustness.

    The computation are done using the 1976-2005 period as reference, and two future periods:
    2036-2065 (mid-century) and 2071-2100 (late-century). The robustness is computed
    following the IPCC AR6 methodology.

    Parameters
    ----------
    data : xr.DataArray
        Input data array with dimensions including 'time', 'scenario', and 'realization'.
    delta_method : str, optional
        Method to compute changes: "absolute" for absolute changes, "relative" for percentage changes.
        Default is "absolute".

    Returns
    -------
    xr.Dataset
        Dataset containing the multi-model mean of the variable for each period and scenario, the computed changes,
        and the robustness categories. A multi-index 'time' dimension combining 'period' and 'scenario' is used.
    """
    data_hist = data.sel(time=slice("1976", "2005"))
    data_mid = data.sel(time=slice("2036", "2065"))
    data_long = data.sel(time=slice("2071", "2100"))

    fractions = xr.concat(
        [
            xens.robustness_fractions(data_mid, data_hist, test="ipcc-ar6-c").assign_coords(period="2036-2065"),
            xens.robustness_fractions(data_long, data_hist, test="ipcc-ar6-c").assign_coords(period="2071-2100"),
        ],
        dim="period",
    )

    robustness_cat = xens.robustness_categories(fractions).rename(f"{data.name}_robustness_categories")

    robustness_coeff = xr.concat(
        [
            xens.robustness_coefficient(data_mid, data_hist.mean("realization")).assign_coords(period="2036-2065"),
            xens.robustness_coefficient(data_long, data_hist.mean("realization")).assign_coords(period="2071-2100"),
        ],
        dim="period",
    ).rename(f"{data.name}_robustness_coefficient")

    data_hist = data_hist.mean("time")
    data_proj = xr.concat(
        [
            data_mid.assign_coords(period="2036-2065"),
            data_long.assign_coords(period="2071-2100"),
        ],
        dim="period",
    ).mean("time")

    if delta_method == "absolute":
        delta = (data_proj - data_hist).mean("realization").rename(f"{data.name}_change")
        if "units" in data.attrs:
            delta.attrs["units"] = data.attrs["units"]
    elif delta_method == "relative":
        delta = ((data_proj - data_hist) / data_hist * 100).mean("realization").rename(f"{data.name}_change")
        delta.attrs["units"] = "%"
    delta.attrs["long_name"] = "Change"

    delta = xr.merge([delta, robustness_cat, robustness_coeff])

    data_hist = data_hist.assign_coords(period="historical").expand_dims("period")

    out = xr.concat(
        [data_hist, data_proj], dim="period"
    ).mean("realization")

    return xr.merge([out, delta])


data = {}
for mtd in methods:
    wheat = "Wheat" if mtd in ['CLIM1', 'CLIM2'] else "WheatLateEarly"

    data[mtd] = []
    for m in clim_models:
        out = []
        for scenario in clim_scenarios:
            fp = [f for f in (OUTPUT_PATH / f'Suitability/{scenario}').glob(f'{wheat}*{m}*{mtd}*')]
            out.append(xr.open_mfdataset(fp, combine='by_coords', parallel=True))
        data[mtd].append(xr.concat(out, dim='time'))
    data[mtd] = xens.create_ensemble(data[mtd], realizations=clim_models).assign_coords(method=mtd)
data : xr.Dataset = xr.concat([data[mtd] for mtd in methods], dim='method').chunk({'realization': -1, "method": -1})

out = []
for v in data.data_vars:
    out.append(period_mmm_change_robustness(data[v], delta_method="absolute"))
data = xr.merge(out)

clim_criteria_vars = [v for v in data.data_vars if not any(n in v for n in ['climate', 'suitability'])]
clim_suitability_vars = [v for v in data.data_vars if "climate" in v]
suitability_vars = [v for v in data.data_vars if "suitability" in v]

data[clim_criteria_vars].to_netcdf(OUTPUT_PATH / f'Suitability/Wheat_Climate-Criteria-Indicators-Suitability_MMM_Changes_Robustness_{res}.nc')
data[clim_suitability_vars].to_netcdf(OUTPUT_PATH / f'Suitability/Wheat_Climate-Suitability_MMM_Changes_Robustness_{res}.nc')
data[suitability_vars].to_netcdf(OUTPUT_PATH / f'Suitability/Wheat_Suitability_MMM_Changes_Robustness_{res}.nc')
