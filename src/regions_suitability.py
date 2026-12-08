"""Regional aggregation of historical and future suitability."""

from pathlib import Path
import pandas as pd
import geopandas as gpd
import xarray as xr
import regionmask as rm
from lsapy.stats import spatial_stats_summary

DATA_PATH = Path(r"r:\DATA\FRLUSDB\Wheat\Suitability")
EXCLUDE_REGIONS = ["La Réunion", "Martinique", "Guadeloupe", "Guyane", "Mayotte"]
PERIODS = {
    "historical": ["1976-2005"],
    "rcp85": ["2036-2065", "2070-2099"],
}

def open_suitability_data(scenario) -> xr.DataArray:
    out = []
    for m in ["CLIM1", "CLIM2", "ECOCLIM"]:
        name = "Wheat" if m.startswith("CLIM") else "WheatLateEarly"
        fp = list((DATA_PATH / scenario).glob(f"{name}_Suitability_{scenario}_*{m}*.nc"))
        out.append(xr.concat([xr.open_dataarray(f) for f in fp], dim="realization").assign_coords(method=m))
    return xr.concat(out, dim="method")

regions = gpd.read_file(r"R:\DATA\GIS-FR\regions-20180101-shp") # .to_crs("EPSG:4326") # WGS84
regions = regions[~regions["nom"].isin(EXCLUDE_REGIONS)]

for scenario in ["historical", "rcp85"]:
    data = open_suitability_data(scenario)
    for p in PERIODS[scenario]:
        data_period = data.sel(time=slice(*p.split("-")))
        df = spatial_stats_summary(
            data_period.to_dataset(name="suitability"),
            regions,
            name="regions",
            mask_kwargs={"names": "nom", "abbrevs": "code_insee"},
            on_dims=["method"],
        )
        df.to_csv(DATA_PATH / f"suitability_summary_{scenario}_{p}.csv", index=False)


data = open_suitability_data("rcp85")
data = data.sel(time=slice("1976", "2005"))

df = spatial_stats_summary(
    data.to_dataset(name="suitability"),
    regions,
    name="regions",
    mask_kwargs={"names": "nom", "abbrevs": "code_insee"},
    on_dims=["method"],
)

