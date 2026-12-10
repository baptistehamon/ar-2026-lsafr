"""Preprocess the yield data from Schauberger et al. (2021) for comparison with suitability."""

import pandas as pd
import numpy as np
from pathlib import Path
import geopandas as gpd

DATAPATH = Path(r"r:\DATA\FRLUSDB")
FOLDER = "2021-001_Schauberger-et-al_Data"

dept_name = {
    "Alpes_Maritimes": "Alpes-Maritimes",
    "Alpes_de_Haute_Provence": "Alpes-de-Haute-Provence",
    "Ardeche": "Ardèche",
    "Ariege": "Ariège",
    "Bas_Rhin": "Bas-Rhin",
    "Bouches_du_Rhone": "Bouches-du-Rhône",
    "Charente_Maritime": "Charente-Maritime",
    "Correze": "Corrèze",
    "Corse_du_Sud": "Corse-du-Sud",
    "Cote_d_Or": "Côte-d'Or",
    "Cotes_d_Armor": "Côtes-d'Armor",
    "Deux_Sevres": "Deux-Sèvres",
    "Drome": "Drôme",
    "Eure_et_Loir": "Eure-et-Loir",
    "Finistere": "Finistère",
    "Haut_Rhin": "Haut-Rhin",
    "Haute_Corse": "Haute-Corse",
    "Haute_Garonne": "Haute-Garonne",
    "Haute_Loire": "Haute-Loire",
    "Haute_Marne": "Haute-Marne",
    "Haute_Saone": "Haute-Saône",
    "Haute_Savoie": "Haute-Savoie",
    "Haute_Vienne": "Haute-Vienne",
    "Hautes_Alpes": "Hautes-Alpes",
    "Hautes_pyrenees": "Hautes-Pyrénées",
    "Hauts_de_Seine": "Hauts-de-Seine",
    "Herault": "Hérault",
    "Ille_et_Vilaine": "Ille-et-Vilaine",
    "Indre_et_Loire": "Indre-et-Loire",
    "Isere": "Isère",
    "Loir_et_Cher": "Loir-et-Cher",
    "Loire_Atlantique": "Loire-Atlantique",
    "Lot_et_Garonne": "Lot-et-Garonne",
    "Lozere": "Lozère",
    "Maine_et_Loire": "Maine-et-Loire",
    "Meurthe_et_Moselle": "Meurthe-et-Moselle",
    "Nievre": "Nièvre",
    "Pas_de_Calais": "Pas-de-Calais",
    "Puy_de_Dome": "Puy-de-Dôme",
    "Pyrenees_Atlantiques": "Pyrénées-Atlantiques",
    "Pyrenees_Orientales": "Pyrénées-Orientales",
    "Rhone": "Rhône",
    "Saone_et_Loire": "Saône-et-Loire",
    "Seine_Maritime": "Seine-Maritime",
    "Seine_Saint_Denis": "Seine-Saint-Denis",
    "Seine_et_Marne": "Seine-et-Marne",
    "Tarn_et_Garonne": "Tarn-et-Garonne",
    "Territoire_de_Belfort": "Territoire-de-Belfort",
    "Val_d_Oise": "Val-d'Oise",
    "Val_de_Marne": "Val-de-Marne",
    "Vendee": "Vendée",
}

data = pd.read_csv(DATAPATH / FOLDER / (FOLDER + "_FILTERED") / "wheat_winter_data_1900-2018_FILTERED.txt", sep=";")
data = data[["department", "year", "yield"]]
data["department"] = data["department"].map(lambda x: dept_name[x] if x in dept_name else x)

# select only data for 1976-2005 historical period
data = data[data["year"].isin(np.arange(1976, 2006))]
data["yield"] = data["yield"].round(1)
data.to_csv(DATAPATH / FOLDER / "wheat_winter_data_1976-2005_FILTERED.csv", index=False)

# mean
data.groupby("department")["yield"].mean().round(1).to_csv(DATAPATH / FOLDER / "wheat_winter_data_1976-2005_MEAN.csv")


# aggregate to regions
depts = gpd.read_file(r"R:\DATA\GIS-FR\departements-20180101-shp")
regions = gpd.read_file(r"R:\DATA\GIS-FR\regions-20180101-shp")
yields = pd.read_csv(DATAPATH / FOLDER / "wheat_winter_data_1976-2005_MEAN.csv")

depts = depts.merge(yields, left_on="nom", right_on="department")
region_yields = gpd.sjoin(depts, regions, how="left", predicate="intersects")[["nuts2", "yield"]].groupby("nuts2").mean().reset_index()
regions = regions.merge(region_yields, left_on="nuts2", right_on="nuts2")[["code_insee", "nom", "nuts2", "yield"]]
regions.to_csv(DATAPATH / FOLDER / "wheat_winter_data_1976-2005_MEAN_by_region.csv", index=False)