# [Article-Repo] Evaluating Land Suitability: The Importance of Agroclimate Indicators Thresholds and Crop Phenology

## Abstract

Agroclimate indicators are a crucial component of agricultural land suitability analysis (LSA); however, relatively small changes in the thresholds used can significantly affect the indicators and, in turn, LSA outcomes. On the other hand, crop phenology is often disregarded in LSA, but ecoclimate indicators – climate indicators based on phenology – offer a better approximation of growing conditions. This study investigates how agroclimate indicator thresholds and crop phenology can influence LSA findings, using wheat in France as a case study. The suitability of wheat was computed using three methods; two – CLIM1 (expert-based) and CLIM2 (literature/physiology-based) – are based on agroclimate indicators, allowing the study of the influence of their thresholds on suitability. The third method – ECOCLIM (phenology-integrated) – differs from CLIM2 in that it computed indicators between phenological stages, allowing the study of the effect of considering crop phenology on suitability. The method's performance was assessed against observed yield over the historical period.
The results highlight the importance of carefully selecting climate indicators and integrating crop phenology to accurately estimate suitability and avoid maladaptation. The findings reveal significant differences in suitability assessments, particularly regarding climate change projections. Considering crop phenology provided a more nuanced understanding of land suitability, capturing the dynamic nature of crop growth stages. This research underscores the need to clearly communicate assumptions and limitations in land suitability analyses, especially when projecting future climate impacts. Recommendations include relying on plant physiology- and phenology-based climate indicators to improve the accuracy of land suitability assessments.

*__Keywords:__ Land Suitability Analysis; Agroclimate Indicators; Crop Phenology; Crop Suitability; Climate Change*

## Contents

This folder contains the code used for the analysis and the notebooks used to generate the figures presented in the manuscript. The [_src_](./src/) directory contqaains the scripts used for the analysis, the [_notebooks_](./notebooks/) directory contains the notebooks used to generate the figures, and the [_figs_](./figs/) directory contains the figures of the manuscript.

### Files

| Name | Description |
| ---------| --------- |
| [`department_suitability.py`](./src/department_suitability.py) | Script to aggregate the historical suitability data to the department level. |
| [`helpers.py`](./src/helpers.py) | Helpers functions. |
| [`indicators_CLIM1.py`](./src/indicators_CLIM1.py) | Script to compute wheat indicator for CLIM1 approach. |
| [`indicators_CLIM2.py`](./src/indicators_CLIM2.py) | Script to compute wheat indicator for CLIM2 approach. |
| [`indicators_ECOCLIM.py`](./src/indicators_ECOCLIM.py) | Script to compute wheat indicator for ECOCLIM approach. |
| [`preprocess_ensemble.py`](./src/preprocess_ensemble.py) | Preprocess the GCM-RCM projection data for ensemble statistics. |
| [`preprocess_yield.py`](./src/preprocess_yield.py) | Preprocess the yield data from Schauberger et al. (2021) for comparison with suitability. |
| [`regions_suitability.py`](./src/regions_suitability.py) | Regional aggregation of historical and future suitability. |
| [`suitability.py`](./src/suitability.py) | Script to compute wheat suitability and multi-model mean changes and robustness. |

### Notebooks

| Name | Description |
| ---------| --------- |
| [`ensemble_stats.ipynb`](./notebooks/ensemble_stats.ipynb) | Notebook to generate Tables S1-S3 of the manuscript. |
| [`performance.ipynb`](./notebooks/performance.ipynb) | Notebook to generate Figure 7 of the manuscript. |
| [`phenology.ipynb`](./notebooks/phenology.ipynb) | Notebook to generate Figures 5 and S1. |
| [`suitability.ipynb`](./notebooks/suitability.ipynb) | Notebook to generate Figures 3-4, 6, and S2-S9. |


### Figures

| Number | Code | Caption |
| ---------| --------- | --------- |
| [Figure 1](./figs/flowchart.png) | | Flowchart of the analysis. |
| [Figure 2](./figs/wheat_yield_fr.png) | | Historical wheat yield in France. |
| [Figure 3](./figs/wheat_climate_criteria_CLIM1vsCLIM2_historical_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the historical suitability between CLIM1 and CLIM2 and the associated difference. |
| [Figure 4](./figs/wheat_suitability_changes_robustness_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the historical wheat suitability and future projected changes between CLIM1, CLIM2 and ECOCLIM. |
| [Figure 5](./figs/indicator_computation_periods.png) | [x](./notebooks/phenology.ipynb) | Comparison of periods used to compute climate indicators. |
| [Figure 6](./figs/wheat_climate_criteria_CLIM2vsECOCLIM_historical_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the historical suitability between CLIM2 and ECOCLIM and the associated difference. |
| [Figure 7](./figs/suitability_yield_comparison.png) | [x](./notebooks/performance.ipynb) | Performance of methods over the historical period. |
| [Figure S1](./figs/wheat_phenology_stages_raw.png) | [x](./notebooks/phenology.ipynb) | Historical dates of phenological stages and projected changes in the future. |
| [Figure S2](./figs/wheat_phenology_stages_raw.png) | [x](./notebooks/suitability.ipynb) | Suitability of the soil criteria. |
| [Figure S3](./figs/wheat_anr_gdd_changes_raw.png) | [x](./notebooks/suitability.ipynb) | Historical wheat suitability and future projected changes of unmodified climate criteria. |
| [Figure S4](./figs/wheat_climate_criteria_CLIM1vsCLIM2_2036-2065_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the mid-century suitability between CLIM1 and CLIM2 and the associated difference. |
| [Figure S5](./figs/wheat_climate_criteria_CLIM2vsECOCLIM_2036-2065_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the mid-century suitability between CLIM2 and ECOCLIM and the associated difference. |
| [Figure S6](./figs/wheat_climate_criteria_CLIM1vsCLIM2_2071-2100_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the end-of-century suitability between CLIM1 and CLIM2 and the associated difference. |
| [Figure S7](./figs/wheat_climate_criteria_CLIM2vsECOCLIM_2071-2100_raw.png) | [x](./notebooks/suitability.ipynb) | Comparison of the end-of-century suitability between CLIM2 and ECOCLIM and the associated difference. |
| [Figure S8](./figs/wheat_suitability_ensemble_stats_CLIM2-CLIM1_raw.png) | [x](./notebooks/suitability.ipynb) | Statistics of differences between CLIM2 and CLIM1 suitability across the GCM/RCM pairs. |
| [Figure S9](./figs/wheat_suitability_ensemble_stats_ECOCLIM-CLIM2_raw.png) | [x](./notebooks/suitability.ipynb) | Statistics of differences between ECOCLIM and CLIM2 suitability across the GCM/RCM pairs. |

## Usage

### Installation

To run the code, you will need to set up a Python environment with the required dependencies. You can do this by creating a new conda environment using the provided `environment.yml` file as follows:

```bash
conda env create -f environment.yml
```

You will also need to install the `pynar` package, which is not yet available on `conda`, nor on `pip`. To install it, you will first need to clone the repository and then install it using `pip`:

```bash
git clone https://forge.inrae.fr/agroclim/Indicators/OutilsPourIndicateurs/fonctionspython/pynar.git
cd pynar
pip install .
```

### Data

The following data is required to conduct the analysis:

| Name | Description | Reference |
| ---- | ----------- |-----------|
| Explore2 | Historical and projected climate data. | Soubeyroux, J.-M., Marson, P., Corre, L., Robin, Y., & Sauquet, E. (2024). Explore 2 dataset: A set of regionalized and bias corrected climate projections for impact studies over France. [Data set]. ESPRI/IPSL. https://doi.org/10.14768/4ABA213F-AD73-431D-B914-88CE1B42468D |
| Information on SAFRAN cells | Soil and terrain information for SAFRAN grid cells. | Bertuzzi, P., Clastre, P., & Aubry, M. (2022). Information sur les mailles SAFRAN [Data set]. Recherche Data Gouv. https://doi.org/10.57745/1PDFNL |
| Crop yields, area and production in France 1900-2018 | Historical observed wheat yields in France. | Schauberger, B., Kato, H., Kato, T., Watanabe, D., & Ciais, P. (2022). French crop yield, area and production data for ten staple crops from 1900 to 2018 at county resolution. Scientific Data, 9(1), 38. https://doi.org/10.1038/s41597-022-01145-4 |
| Contours des départements français issus d'OpenStreetMap | Shapefile of French departments. | OpenStreetMap contributors under ODbL licence ([URL](https://www.data.gouv.fr/datasets/contours-des-departements-francais-issus-d-openstreetmap)) |
| Contours des régions françaises sur OpenStreetMap | Shapefile of French regions. | OpenStreetMap contributors under ODbL licence ([URL](https://www.data.gouv.fr/datasets/contours-des-regions-francaises-sur-openstreetmap)) |

### Analysis

The analysis can be reproduced by running the scripts in the [_src_](./src/) directory. Note that the paths to the data files need to be updated. The scripts should be run in the following order:

1. `indicators_<method>.py` to compute the climate and ecoclimate indicators for the LSA for the three methods (CLIM1, CLIM2, ECOCLIM).
2. `suitability.py` to conduct the LSA for the three methods (the scripts will need to be run three times, one for each method, by changing the `mtd` variable in the script Line 24).
3. `regions_suitability.py` to aggregate the suitability results at the regional level.
4. `department_suitability.py` to aggregate the suitability results at the department level.
5. `preprocess_yield.py` to prepare the observed yield data for comparison with suitability.
6. `preprocess_ensemble.py` to prepare the GCM-RCM projection data for ensemble statistics.
