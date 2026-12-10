"""Preprocess the GCM-RCM projection data for ensemble statistics."""


from pathlib import Path
import xarray as xr
from xclim.indicators import atmos
from dask.diagnostics import ProgressBar

# Path to the data
MODELS = [
    "CNRM-CERFACS-CNRM-CM5_CNRM-ALADIN63",
    "ICHEC-EC-EARTH_MOHC-HadREM3-GA7-05",
    "MOHC-HadGEM2-ES_CLMcom-CCLM4-8-17",
    "MOHC-HadGEM2-ES_CNRM-ALADIN63"
]
SCENARIOS = ["historical", "rcp85"]
PERIODS = [("1976", "2005"), ("2036", "2065"), ("2071", "2100")]
DATAPATH = Path(r"R:\DATA\EXPLORE2")

def open_variable(variable):
    out = []
    for m in MODELS:
        files = [f for f in (DATAPATH / m).rglob("*.nc")]
        files = [f for f in files if variable in f.name]
        out.append(xr.open_mfdataset(files).assign_coords({"realization": m}))
    out = xr.concat(out, dim="realization")
    return xr.concat([out, out.mean(dim="realization").assign_coords({"realization": "Ensemble mean"})], dim="realization")

tas = open_variable("tasAdjust")
annual = atmos.tg_mean(ds=tas.rename({"tasAdjust": "tas"}), freq="YS")
with ProgressBar():
    annual = annual.to_netcdf(DATAPATH / "EXPLORE2-tas_annual_1950-2100.nc")
season = atmos.tg_mean(ds=tas.rename({"tasAdjust": "tas"}), freq="QS-DEC")
with ProgressBar():
    season = season.to_netcdf(DATAPATH / "EXPLORE2-tas_seasonal_1950-2100.nc")

pr = open_variable("prtotAdjust")
annual = atmos.precip_accumulation(ds=pr.rename({"prtotAdjust": "pr"}), freq="YS")
with ProgressBar():
    annual = annual.to_netcdf(DATAPATH / "EXPLORE2-pr_annual_1950-2100.nc")
season = atmos.precip_accumulation(ds=pr.rename({"prAdjust": "pr"}), freq="QS-DEC")
with ProgressBar():
    season = season.to_netcdf(DATAPATH / "EXPLORE2-pr_seasonal_1950-2100.nc")
