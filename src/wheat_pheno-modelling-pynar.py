# Example pynar
from pathlib import Path

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
from xclim.core.units import convert_units_to
from xclim.indicators.atmos import tg_days_above

import pynar

DATA_PATH = r'C:\Users\1116_temp1\Documents\DATA'
# files = [f for f in (Path(DATA_PATH) / "NEX-GDDP-CMIP6/ACCESS-CM2/ssp245/").glob('*.nc')] # NZ
files = [f for f in (Path(DATA_PATH) / "EXPLORE2/CNRM-CERFACS-CNRM-CM5_CNRM-ALADIN63/rcp85").glob('*.nc')] # FR

tas = xr.open_dataset(files[5])

# subset of data
tas = tas.sel(time=slice("2010", "2019"))

# redefine coordinates
tas['x'] = tas.lon[0,:].values
tas['x'].attrs.update(tas.lon.attrs)
tas['y'] = tas.lat[:,0].values
tas['y'].attrs.update(tas.lat.attrs)
tas = tas.drop_vars(["lon", "lat", "LambertParisII"]).rename({"x": "lon", "y": "lat", "tasAdjust": "tas"})
# Convert temperature to Celsius
tas['tas'] = convert_units_to(tas['tas'], 'degC')

# Define parameters
params = pynar.load_parameters(
    TCXSTOP = 100,
    TDMIN = 0.0,
    TDMAX = 28.0,
    SENSIPHOT = 0,
    PHOBASE = 6.3,
    PHOSTAT = 20,
    TFROID = 6.5,
    AMPFROID = 10,
    JVCMINI = 7,
    jvc = 55
)
BBCH=[120,210,260,245,700]

# Init stage 0
ds_example = tas.resample(time='YS').mean(dim='time')
s0 = xr.full_like(ds_example, 288, dtype=int)
s0 = xr.where(ds_example.notnull(), s0, np.nan)
s0["time"] = ds_example['time'].dt.year
s0 = s0.rename({"time": "year", 'tas': 'stage'})
s0["stage"].attrs.update({"units": "doy"})

s1 = pynar.proccess_all_year(
    tas,
    s0,
    two_years_culture=True,
    GDD=BBCH[0],
    latitude="lat",
    longitude="lon",
    vernalisation=False,
    photoperiode=False,
    params=params,
    varName="tas"
)
s1 = s1.where(s1 <= 366)
s2 = pynar.proccess_all_year(
    tas,
    s1,
    two_years_culture=True,
    GDD=BBCH[1],
    latitude="lat",
    longitude="lon",
    vernalisation=False,
    photoperiode=False,
    params=params,
    varName="tas"
)
s3 = pynar.proccess_all_year(
    tas,
    s2,
    two_years_culture=True,
    GDD=BBCH[2],
    latitude="lat",
    longitude="lon",
    vernalisation=False,
    photoperiode=False,
    params=params,
    varName="tas"
)
s4 = pynar.proccess_all_year(
    tas,
    s3,
    two_years_culture=True,
    GDD=BBCH[3],
    latitude="lat",
    longitude="lon",
    vernalisation=False,
    photoperiode=False,
    params=params,
    varName="tas"
)
s5 = pynar.proccess_all_year(
    tas,
    s4,
    two_years_culture=True,
    GDD=BBCH[4],
    latitude="lat",
    longitude="lon",
    vernalisation=False,
    photoperiode=False,
    params=params,
    varName="tas"
)

s4 = s4.rename({"year": "time"})
s5 = s5.rename({"year": "time"})

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
s5['stage'].isel(time=1).plot(ax=ax[0, 0], cmap='viridis', vmin=0, vmax=366)
s5['stage'].isel(time=2).plot(ax=ax[0, 1], cmap='viridis', vmin=0, vmax=366)
s5['stage'].isel(time=3).plot(ax=ax[1, 0], cmap='viridis', vmin=0, vmax=366)
s5['stage'].isel(time=4).plot(ax=ax[1, 1], cmap='viridis', vmin=0, vmax=366)
plt.show()


hdaystmax20 = pynar.compute_indicator_netcdf(tas, NameIndicator= "hdaystmax", Name_output= "sup20", varName="tasmax", two_years_culture= True, start_stage=s4, end_stage=s5, threshold=20)
hdaystmax20["sup20"] = hdaystmax20["sup20"].where(ds_example["tasmax"].isel(time=0).notnull(), np.nan)

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
hdaystmax20['sup20'].isel(year=1).plot(ax=ax[0, 0])
hdaystmax20['sup20'].isel(year=2).plot(ax=ax[0, 1])
hdaystmax20['sup20'].isel(year=3).plot(ax=ax[1, 0])
hdaystmax20['sup20'].isel(year=4).plot(ax=ax[1, 1])
plt.show()
