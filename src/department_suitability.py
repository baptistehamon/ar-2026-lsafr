"""Script to aggregate the historical suitability data to the department level."""

from pathlib import Path
import pandas as pd
import geopandas as gpd
import xarray as xr
import regionmask as rm

DATA_PATH = Path(r"r:\DATA\FRLUSDB\Wheat\Suitability")

def open_suitability_data() -> xr.DataArray:
    out = []
    for m in ["CLIM1", "CLIM2", "ECOCLIM"]:
        if m == "ECOCLIM":
            name = "WheatLateEarly"
        else:
            name= "Wheat"
        fp = list((DATA_PATH / "historical").glob(f"{name}_Suitability_historical_*{m}*.nc"))
        out.append(xr.concat([xr.open_dataarray(f) for f in fp], dim="realization").assign_coords(method=m))
        
    return xr.concat(out, dim="method")

depts = gpd.read_file(r"R:\DATA\GIS-FR\departements-20180101-shp").to_crs("EPSG:4326") # WGS84

data = open_suitability_data()
data = data.sel(time=slice("1976", "2005"))

mask = rm.from_geopandas(depts, names="nom", name="departments")
mask = mask.mask_3D(data.isel(time=0, method=0, realization=0).drop_vars(["time", "method", "realization"]))

df_stats = []
for r in mask["region"].values:
    df = data.where(mask.sel(region=r)).median(dim=["x", "y", "realization"], skipna=True).to_dataframe().reset_index()
    name = df.pop("names").rename("name")
    df.insert(0, "name", name)
    df_stats.append(df.drop(columns=["region", "abbrevs"]))
df_stats = pd.concat(df_stats)
df_stats["time"] = df_stats["time"].dt.year

df_stats.to_csv(DATA_PATH / "wheat-suitability_departments_1976-2005.csv", index=False)
