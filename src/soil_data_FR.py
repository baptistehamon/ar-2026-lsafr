from pathlib import Path
import pandas as pd
import geopandas as gpd
import numpy as np
import xarray as xr
import pyproj
from geocube.api.core import make_geocube
from rasterio.warp import reproject, Resampling, calculate_default_transform
import rasterio

import matplotlib.pyplot as plt

DATA_PATH = Path(r"R:\DATA\GIS-FR")
CLIMDATA_PATH = Path(r"R:\DATA\EXPLORE2")

# Categorical mapping before converting to xarray
def cat_to_int(df, cat_col):
    """Convert categorical values to integers based on a mapping."""
    cat_mapping = {}
    for c in cat_col:
        cat_mapping[c] = {k:v for v,k in enumerate(df[c].dropna().unique())}
        df[c] = df[c].map(cat_mapping[c])
        cat_mapping[c] = [f'{v}={k}' for k,v in cat_mapping[c].items()]
    return df, cat_mapping

# CONVERTING SHP TO NETCDF
# Open files
layer = gpd.read_file(DATA_PATH / 'SOL-Safran' / 'safran.gpkg')
safran_coords = pd.read_csv(DATA_PATH / 'SOL-Safran' / 'safran_coords.csv', sep=';')

# Merge soil data with safran coordinates
layer = layer.merge(safran_coords, on='cell', how='outer').drop(columns=['geometry'])
        
layer, cat_mapping = cat_to_int(layer, ['dept', 'region2016', 'region', 'nature'])


# Convert to xarray
ds = layer.set_index(['x', 'y']).to_xarray().transpose()
ds = ds.set_coords(['lon', 'lat']) # set WSG84 coords

# Reassign coords attributes
ds['x'].attrs.update({
    "units": "m",
    "long_name": "x coordinate of projection",
    "standard_name": "projection_x_coordinate",
    "axis": "X",
    "crs": "EPSG:27572"}
)
ds['y'].attrs.update({
    "units": "m",
    "long_name": "y coordinate of projection",
    "standard_name": "projection_y_coordinate",
    "axis": "Y",
    "crs": "EPSG:27572"}
)
ds['lon'].attrs.update({
    "units": "degrees_east",
    "long_name": "longitude coordinate",
    "standard_name": "longitude",
    "CoordinateAxisType": "Lon",
    "crs": "EPSG:4326"}
)
ds['lat'].attrs.update({
    "units": "degrees_north",
    "long_name": "latitude coordinate",
    "standard_name": "latitude",
    "CoordinateAxisType": "Lat",
    "crs": "EPSG:4326"}
)

# Reassign data attributes
ds["cell"].attrs.update({
    "description": "Numéro de la maille SAFRAN",
    "en_description": "SAFRAN cell number"}
)

ds['altitude'].attrs.update({
    "units": "m",
    "description": "Altitude moyenne de la maille",
    "en_description": "Average altitude",}
)

ds['dept'].attrs.update({
    "description": "Départment",
    "en_description": "Department",
    "cat_mapping": cat_mapping['dept']}
)

ds['region2016'].attrs.update({
    "description": "Région",
    "en_description": "Region",
    "cat_mapping": cat_mapping['region2016']}
)

ds['region'].attrs.update({
    "description": "Région avant 2016",
    "en_description": "Region before 2016",
    "cat_mapping": cat_mapping['region']}
)

ds['nature'].attrs.update({
    "description": "Localisation",
    "en_description": "Location",
    "cat_mapping": cat_mapping['nature']}
)

ds['clc_211'].attrs.update({
    "units": "%",
    "description": "Terres arables hors périmètres d'irrigation",
    "en_description": "Non-irrigated arable land"}
)

ds['clc_221'].attrs.update({
    "units": "%",
    "description": "Vignobles",
    "en_description": "Vineyards"}
)

ds['clc_222'].attrs.update({
    "units": "%",
    "description": "Verger et petits fruits",
    "en_description": "Fruit trees and berry plantations"}
)

ds['clc_231'].attrs.update({
    "units": "%",
    "description": "Prairies",
    "en_description": "Pastures"}
)

ds['clc_241'].attrs.update({
    "units": "%",
    "description": "Cultures annuelles associées aux cultures permanentes",
    "en_description": "Annual crops associated with permanent crops"}
)

ds['clc_242'].attrs.update({
    "units": "%",
    "description": "Systèmes culturaux et parcellaires complexes",
    "en_description": "Complex cultivation patterns"}
)

ds['clc_311'].attrs.update({
    "units": "%",
    "description": "Forêts de feuillus",
    "en_description": "Broad-leaved forests"}
)

ds['clc_312'].attrs.update({
    "units": "%",
    "description": "Forêts de conifères",
    "en_description": "Coniferous forests"}
)

ds['clc_313'].attrs.update({
    "units": "%",
    "description": "Forêts mélangées",
    "en_description": "Mixed forests"}
)

ds['rupro'].attrs.update({
    "units": "mm",
    "description": "Réserve utile",
    "en_description": "Available water capacity"}
)

ds["rupromin"].attrs.update({
    "units": "mm",
    "description": "Réserve utile minimale",
    "en_description": "Minimum available water capacity"}
)

ds['rupromax'].attrs.update({
    "units": "mm",
    "description": "Réserve utile maximale",
    "en_description": "Maximum available water capacity"}
)

ds['pro'].attrs.update({
    "units": "cm",
    "description": "Profondeur du sol",
    "en_description": "Soil depth"}
)

ds['hpf'].attrs.update({
    "units": "%",
    "description": "Humidité au point de flétrissement",
    "en_description": "Wilting point"}
)

ds['hcc'].attrs.update({
    "units": "%",
    "description": "Humidité à la capacité au champ",
    "en_description": "Field capacity"}
)

ds['hsat'].attrs.update({
    "units": "%",
    "description": "Humidité à saturation",
    "en_description": "Moisture at saturation"}
)

ds.attrs.update({
    "title": "Information sur les mailles SAFRAN",
    "description": "Fichier regroupant plusieurs attributs rattachés à la maille SAFRAN (8kmx8km) : - attributs géographiques "
    "(coordonnées et altitude), - attributs sol, - occupation du sol, - découpage administratif, Résultats, méthodologie et codes "
    "de calcul à partir des données d'occupation du sol provenant de Corine Land Cover (2012) et des données de sol de la Base de "
    "Données Géographique des Sols de France à l'échelle du 1 / 1 000 000 (BDGSF - doi:10.15454/BPN57S). Ces données sont "
    "utilisées dans SEASON et SICLIMA pour le choix de mailles et le calcul du bilan hydrique, de la phénologie et des indicateurs "
    "agro- ou éco-climatiques. French (2022-05-30) ",
    "subject": "Earth and Environmental Sciences; Agricultural Sciences",
    "keywords": "Agronomy, Soil water balance, Workflow, Soil database",
    "url": "https://doi.org/10.57745/1PDFNL",
    "source_file": "safran.gpkg",

})

# Save to netcdf
# ds.to_netcdf(DATA_PATH / 'SOL-Safran' / 'safran.nc')


## Drainage - HWSD2
hwsd2 = gpd.read_file(DATA_PATH/ 'HWSD2/HWSD2_France.shp')
hwsd2.loc[hwsd2['DRAINAGE'].isnull(), "DRAINAGE"] = "None"

mapping = {
    'E': 1,
    'SE': 2,
    'W': 3,
    'MW': 4,
    'I': 5,
    'P': 6,
    'VP': 7,
    'None': 0
}
hwsd2['DRAINAGE'] = hwsd2['DRAINAGE'].map(mapping)

da = make_geocube(
    hwsd2,
    measurements=["DRAINAGE"],
    like=ds.rio.write_crs("EPSG:27572"),
).rename({"DRAINAGE": "drainage"}).drop_vars(['spatial_ref'])
da["drainage"].attrs.update({
    "units": "Class",
    "description": "Reference Soil Drainage",
    'cat_mapping': [f'{v}={k}' for k,v in mapping.items()],
    "url": "https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v20/en/"
})
da = da.where(ds['cell'].notnull())

# Save to netcdf
da.to_netcdf(DATA_PATH / 'HWSD2' / 'HWSD2_drainage_safran.nc')

# SLOPE
# resample slope
def reproj_match(infile, match, outfile):
    """Reproject a file to match the shape and projection of existing raster. 
    
    Parameters
    ----------
    infile : (string) path to input file to reproject
    match : (string) path to raster with desired shape and projection 
    outfile : (string) path to output file tif
    """
    # open input
    with rasterio.open(infile) as src:
        src_transform = src.transform
        
        # open input to match
        with rasterio.open(match) as match:
            dst_crs = match.crs
            
            # calculate the output transform matrix
            dst_transform, dst_width, dst_height = calculate_default_transform(
                src.crs,     # input CRS
                dst_crs,     # output CRS
                match.width,   # input width
                match.height,  # input height 
                *match.bounds,  # unpacks input outer boundaries (left, bottom, right, top)
            )

        # set properties for output
        dst_kwargs = src.meta.copy()
        dst_kwargs.update({"crs": dst_crs,
                           "transform": dst_transform,
                           "width": dst_width,
                           "height": dst_height,
                           "nodata": src.nodata})
        print("Coregistered to shape:", dst_height,dst_width,'\n Affine',dst_transform)
        # open output
        with rasterio.open(outfile, "w", **dst_kwargs) as dst:
            # iterate through bands and write using reproject function
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=dst_transform,
                    dst_crs=dst_crs,
                    resampling=Resampling.nearest)

# Reproject slope to grid safran
dem_path = DATA_PATH / 'MNT' / 'slope_FR_LambertzoneII_100m.tif'
example_fp = CLIMDATA_PATH / 'example_safran_grid.tif'

reproj_match(
    infile=dem_path,
    match=example_fp,
    outfile=DATA_PATH / 'MNT' / 'slope_FR_safran_test.tif'
)

# Slope
da = xr.open_dataarray(DATA_PATH / f'MNT/slope_FR_safran.tif' , engine='rasterio')
da.name = 'slope'
da = da.sel(band=1).drop_vars('band').drop_attrs().assign_attrs({
    'name': 'band 1',
    'long_name': 'Slope',
    'units': 'degrees',
    'source': 'DEM France',
    'url': 'https://www.data.gouv.fr/fr/datasets/modele-numerique-de-terrain-mnt-france-metropolitaine-et-drom/'
}).drop_vars(['spatial_ref'])

# Save to netcdf
# da.to_netcdf(DATA_PATH / 'MNT' / 'slope_safran.nc')


# # Merge all sol data
# ds_sol = xr.open_dataset(DATA_PATH / 'SOL-Safran' / 'safran.nc')[["hsat", "rupro", "hcc", "pro", "hpf"]]
# da_drain = xr.open_dataarray(DATA_PATH / 'HWSD2' / 'HWSD2_drainage_safran.nc')
# ds_slp = xr.open_dataset(DATA_PATH / 'MNT' / 'slope_safran.nc')
# ds = xr.merge([ds_sol, da_drain, ds_slp])
# ds.to_netcdf(DATA_PATH.parent / "FRLUSDB/SuitabilityIndicators/safran_soil-indicators.nc")