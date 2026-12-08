"""Script to plot wheat suitability and methods comparison."""

from pathlib import Path
import numpy as np
import xarray as xr
import matplotlib as mpl
import matplotlib.pyplot as plt

INDICATORS_PATH = Path(r'R:\DATA\FRLUSDB\indicators')
OUTPUT_PATH = Path(r'R:\DATA\FRLUSDB\Wheat')
FIG_PATH = Path(r'\\file\Usersb$\bha170\Home\My Documents\PROJECTS\Articles\2025-LSAFR\FIGs')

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
methods = ["CLIM1", "CLIM2", "ECOCLIM"]

periods = {
    "historical": "Historical",
    "2036-2065": "Mid-Century (2036-2065)",
    "2071-2100": "Late-Century (2071-2100)"
}

soil_vars = {
    "slope": "Slope",
    "potential_root_depth": "Potential Root Depth",
    "profile_available_water": "Profile Available Water",
    "drainage_class": "Drainage Class"
}
clim_vars = {
    "annual_rainfall_excess": "Annual Rainfall Excess",
    "winter_frost_frequency": "Winter Frost Frequency",
    "growth_frost_frequency": "Growth Frost Frequency",
    "flowering_heat_frequency": "Flowering Heat Frequency",
    "growing_degree_days": "Growing Degree Days",
}

variables = {**soil_vars, **clim_vars}

# ----------------------------------------------------------------------------- #
# FUNCTIONS AND SETTINGS
# Define colormaps
suitability_boundnorm = mpl.colors.BoundaryNorm(np.arange(0, 1.1, 0.1), mpl.colormaps["cividis"].N)
change_boundnorm = mpl.colors.BoundaryNorm(np.arange(-0.55, 0.6, 0.1), mpl.colormaps["PiYG"].N, extend='both')
diff_boundnorm = mpl.colors.BoundaryNorm(np.arange(-0.9, 1, 0.2), mpl.colormaps["PRGn"].N, extend='both')
pheno_boundnorm = mpl.colors.BoundaryNorm(
    [-28, -21, -14, -7, -0.5, 0.5, 7, 14, 21, 28], mpl.colormaps["BrBG"].N, extend='both'
)

def plt_robustness_categories(da, ax):
    r"""
    Plot robustness categories.

    The function overlays hatching patterns on a map to represent different robustness categories from
    `xclim.ensemble.robutness_categories` computed based on `xclim.ensemble.robutness_fractions`
    'ipcc-ar6-c' approach. A 'xxx' hatching pattern indicates conflicting signals, while a '\\\\\' pattern
    indicates no change or no signal. Robust signals are left unhatched.

    Parameters
    ----------
    da : xarray.DataArray
        DataArray containing robustness categories (`xclim.ensemble.robutness_categories` output).
    ax : matplotlib.axes.Axes
        The axis on which to plot the robustness categories.
    """
    for val, ha in zip(da.flag_values, [None, "\\\\\\", "xxx"], strict=False):
        ax.pcolor(
            da.longitude,
            da.latitude,
            da.where(da == val),
            hatch=ha,
            cmap=mpl.colors.ListedColormap(["none"]),
        )

def robustness_categories_lgd(ax, **kwargs):
    r"""
    Add a legend for robustness categories.

    The robustness categories are represented by different hatching patterns:
    - No hatching: Robust signal
    - '\\\\\': No change or no signal
    - 'xxx': Conflicting signal

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The axis on which to add the legend.
    **kwargs : dict
        Additional keyword arguments to pass to `matplotlib.pyplot.legend()`.
    """
    handles = [
        mpl.patches.Rectangle((0, 0), 2, 2, fill=False, hatch=h, label=lbl)
        for h, lbl in zip(
            ["", "\\\\\\", "xxx"], ["Robust signal", "No change or no signal", "Conflicting signal"], strict=False
        )
    ]
    ax.legend(handles=handles, **kwargs)

# ----------------------------------------------------------------------------- #
# OPEN SUITABILITY DATA
soil_fp = [f for f in (OUTPUT_PATH / 'Suitability/rcp85').glob(f'*soilTerrain*')]
fp = [f for f in (OUTPUT_PATH / f'Suitability').glob(f'*.nc')]
data = xr.open_mfdataset(fp, combine='by_coords')
data = xr.merge([xr.open_mfdataset(soil_fp, combine='by_coords'),data])
data = data.rename({'lat': 'latitude', 'lon': 'longitude', "x": "lon", "y": "lat"})

### Plot criteria suitability for historical period
period = "historical"
for method in methods:
    fig, axs = plt.subplots(3, 3, figsize=(12,15))
    fig.subplots_adjust(left=0.05, right=0.95, top=0.925, bottom=0.05, hspace=0.12, wspace=0.05)
    axs = axs.flatten()
    for i, ax in enumerate(axs):
        _var = list(variables.keys())[i]
        ax.axis('off')
        if method == "ECOCLIM" and _var == "growing_degree_days":
            continue
        data.sel({"method": method, "period": period})[_var].plot(
            ax=ax, cmap='cividis',
            norm=suitability_boundnorm,
            add_colorbar=False
        )
        ax.set_title(variables[_var])
    fig.colorbar(mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'), ax=axs, orientation='horizontal', fraction=0.02, pad=0.04, label='Suitability')
    plt.suptitle(f"Historical Wheat Criteria Suitability - {method}", fontsize=14, fontweight='bold', ha='center')
    # plt.savefig(FIG_PATH / f'wheat_suitability_historical_{method}.png', dpi=300)
    plt.show()

# Plot climate criteria changes between historical and future periods
for method in methods:
    for period in ["2036-2065", "2071-2100"]:
        if method == "ECOCLIM":
            fig, axs = plt.subplots(2, 2, figsize=(9,12))
        else:
            fig, axs = plt.subplots(3, 2, figsize=(9,15))
        fig.subplots_adjust(left=0.05, right=0.95, top=0.925, bottom=0.05, hspace=0.12, wspace=0.05)
        axs = axs.flatten()
        for i, ax in enumerate(axs):
            _var = list(clim_vars.keys())[i]
            ax.axis('off')
            # if method == "ECOCLIM" and _var == "growing_degree_days":
            #     continue
            data.sel({"method": method, "period": period})[f"{_var}_change"].plot(
                ax=ax, cmap='PiYG',
                norm=change_boundnorm,
                add_colorbar=False
            )
            plt_robustness_categories(
                data.sel({"method": method, "period": period})[f"{_var}_robustness_categories"],
                ax
            )
            ax.set_title(clim_vars[_var])
        axs[-1].axis('off')
        fig.colorbar(mpl.cm.ScalarMappable(norm=change_boundnorm, cmap='PiYG'), ax=axs, orientation='horizontal', fraction=0.02, pad=0.04, label='Change in Suitability')
        plt.suptitle(f"Wheat Climate Criteria Suitability Change - {method} - {periods[period]}", fontsize=14, fontweight='bold', ha='center')
        # plt.savefig(FIG_PATH / f'wheat_suitability_change_{method}_{period}.png', dpi=300)
        plt.show()

# ----------------------------------------------------------------------------- #
# PLOT SOIL CRITERIA
letters = ['(a)', '(b)', '(c)', '(d)']
fig, axs = plt.subplots(2, 2, figsize=(8,9))
fig.subplots_adjust(left=0.05, right=0.95, top=0.92, bottom=0.05, hspace=0.12, wspace=0.05)
axs = axs.flatten()
for i, v in enumerate(soil_vars):
    axs[i].axis('off')
    data[v].plot(
        ax=axs[i], cmap='cividis',
        norm=suitability_boundnorm,
        add_colorbar=False
    )
    axs[i].set_title(f"{letters[i]} {soil_vars[v]}")
fig.colorbar(
    mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'),
    ax=axs,
    orientation='horizontal',
    fraction=0.02,
    pad=0.04,
    label='Suitability',
    shrink=0.5
)
plt.savefig(FIG_PATH / f'wheat_soil_criteria_raw.png', dpi=300)
plt.savefig(FIG_PATH / f'wheat_soil_criteria_raw.svg', dpi=300)
# plt.show()
plt.close()

# ----------------------------------------------------------------------------- #
# PLOT CLIMATE CRITERIA COMPARISONS BETWEEN METHODS
letters = ['(a)', '(b)', '(c)']

# CLIM1 vs CLIM2
for period in data.period.values:
    data_period = data.sel(period=period)

    fig, axs = plt.subplots(3, 3, figsize=(12,12))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.05, hspace=0.1, wspace=0.0)
    for i, v in enumerate(["winter_frost_frequency", "growth_frost_frequency", "flowering_heat_frequency"]):
        # methods labels
        if i == 0:
            plt.text(0.5, 1.12, 'CLIM1', ha='center', va='bottom', transform=axs[0,0].transAxes, fontsize=12)
            plt.text(0.5, 1.13, 'CLIM2', ha='center', va='bottom', transform=axs[0,1].transAxes, fontsize=12)
            plt.text(0.5, 1.14, 'Difference (CLIM2 - CLIM1)', ha='center', va='bottom', transform=axs[0,2].transAxes, fontsize=12)
        # clim1
        data_period.sel({"method":"CLIM1"})[v].plot(
            ax=axs[i,0], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        plt.text(0.01, 1.05, f"{letters[i]} {variables[v]}", ha='left', va='bottom', transform=axs[i,0].transAxes, fontsize=11)
        axs[i, 0].set_title("")
        axs[i,0].axis('off')
        # clim2
        data_period.sel({"method":"CLIM2"})[v].plot(
            ax=axs[i,1], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        axs[i, 1].set_title("")
        axs[i,1].axis('off')
        # difference
        (data_period.sel({"method":"CLIM2"})[v] - data_period.sel({"method":"CLIM1"})[v]
        ).plot(
            ax=axs[i,2], cmap='RdYlGn', norm=diff_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        axs[i, 2].set_title("")
        axs[i,2].axis('off')

    # Add colorbars
    fig.colorbar(
        mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'),
        ax=axs[:, 0:2],
        orientation='horizontal',
        fraction=0.02,
        pad=0.04,
        label='Suitability',
        shrink=0.5
    )
    cbar = fig.colorbar(
        mpl.cm.ScalarMappable(norm=diff_boundnorm, cmap='RdYlGn'),
        ax=axs[:,2], orientation='horizontal',
        fraction=0.02, pad=0.04, label='Difference',
    )
    cbar.ax.tick_params(length=0, which="minor")
    cbar.ax.set_xticks(np.arange(-0.8, 1, 0.4))
    plt.savefig(FIG_PATH / f'wheat_climate_criteria_CLIM1vsCLIM2_{period}_raw.png', dpi=300)
    plt.savefig(FIG_PATH / f'wheat_climate_criteria_CLIM1vsCLIM2_{period}_raw.svg', dpi=300)
    # plt.show()
    plt.close()

# CLIM2 vs ECOCLIM
for period in data.period.values:
    data_period = data.sel(period=period)

    fig, axs = plt.subplots(3, 3, figsize=(12,12))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.05, hspace=0.1, wspace=0.0)
    for i, v in enumerate(["winter_frost_frequency", "growth_frost_frequency", "flowering_heat_frequency"]):
        # methods labels
        if i == 0:
            plt.text(0.5, 1.12, 'CLIM2', ha='center', va='bottom', transform=axs[0,0].transAxes, fontsize=12)
            plt.text(0.5, 1.13, 'ECOCLIM', ha='center', va='bottom', transform=axs[0,1].transAxes, fontsize=12)
            plt.text(0.5, 1.14, 'Difference (ECOCLIM - CLIM2)', ha='center', va='bottom', transform=axs[0,2].transAxes, fontsize=12)
        # clim2
        data_period.sel({"method":"CLIM2"})[v].plot(
            ax=axs[i,0], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        plt.text(0.01, 1.05, f"{letters[i]} {variables[v]}", ha='left', va='bottom', transform=axs[i,0].transAxes, fontsize=11)
        axs[i, 0].set_title("")
        axs[i,0].axis('off')
        # ecoclim
        data_period.sel({"method":"ECOCLIM"})[v].plot(
            ax=axs[i,1], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        axs[i, 1].set_title("")
        axs[i,1].axis('off')
        # difference
        (data_period.sel({"method":"ECOCLIM"})[v] - data_period.sel({"method":"CLIM2"})[v]
        ).plot(
            ax=axs[i,2], cmap='RdYlGn', norm=diff_boundnorm, add_colorbar=False, x="longitude", y="latitude"
        )
        axs[i, 2].set_title("")
        axs[i,2].axis('off')

    # Add colorbars
    fig.colorbar(
        mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'),
        ax=axs[:, 0:2],
        orientation='horizontal',
        fraction=0.02,
        pad=0.04,
        label='Suitability',
        shrink=0.5
    )
    cbar = fig.colorbar(
        mpl.cm.ScalarMappable(norm=diff_boundnorm, cmap='RdYlGn'),
        ax=axs[:,2], orientation='horizontal',
        fraction=0.02, pad=0.04, label='Difference',
    )
    cbar.ax.tick_params(length=0, which="minor")
    cbar.ax.set_xticks(np.arange(-0.8, 1, 0.4))
    plt.savefig(FIG_PATH / f'wheat_climate_criteria_CLIM2vsECOCLIM_{period}_raw.png', dpi=300)
    plt.savefig(FIG_PATH / f'wheat_climate_criteria_CLIM2vsECOCLIM_{period}_raw.svg', dpi=300)
    # plt.show()
    plt.close()

# ----------------------------------------------------------------------------- #
# PLOT FUTURE CHANGES AND ROBUSTNESS
suitability = data['suitability']
changes = data['suitability_change']
robustness = data['suitability_robustness_categories']

fig = plt.figure(figsize=(12,12))
axs = fig.subplot_mosaic("ABC;DEF;GHI;JKL", height_ratios=[1,1,1,0.075])
# fig, axs = plt.subplots(3, 3, figsize=(12,12))
fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.05, hspace=0.1, wspace=0.0)
# period labels
plt.text(0.5, 1.12, '1980-2009', ha='center', va='bottom', transform=axs["A"].transAxes, fontsize=12)
plt.text(0.5, 1.13, '2036-2065', ha='center', va='bottom', transform=axs["B"].transAxes, fontsize=12)
plt.text(0.5, 1.14, '2071-2100', ha='center', va='bottom', transform=axs["C"].transAxes, fontsize=12)
# CLIM1
plt.text(0.01, 1.05, '(a) CLIM1', ha='left', va='bottom', transform=axs["A"].transAxes, fontsize=11)
suitability.sel({"method":"CLIM1", "period":"historical"}).plot(
    ax=axs["A"], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
changes.sel({"method":"CLIM1", "period":"2036-2065"}).plot(
    ax=axs["B"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"CLIM1", "period":"2036-2065"}), axs["B"])
changes.sel({"method":"CLIM1", "period":"2071-2100"}).plot(
    ax=axs["C"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"CLIM1", "period":"2071-2100"}), axs["C"])
# CLIM2
plt.text(0.01, 1.05, '(b) CLIM2', ha='left', va='bottom', transform=axs["D"].transAxes, fontsize=11)
suitability.sel({"method":"CLIM2", "period":"historical"}).plot(
    ax=axs["D"], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
changes.sel({"method":"CLIM2", "period":"2036-2065"}).plot(
    ax=axs["E"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"CLIM2", "period":"2036-2065"}), axs["E"])
changes.sel({"method":"CLIM2", "period":"2071-2100"}).plot(
    ax=axs["F"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"CLIM2", "period":"2071-2100"}), axs["F"])
# ECOCLIM
plt.text(0.01, 1.05, '(c) ECOCLIM', ha='left', va='bottom', transform=axs["G"].transAxes, fontsize=11)
suitability.sel({"method":"ECOCLIM", "period":"historical"}).plot(
    ax=axs["G"], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
changes.sel({"method":"ECOCLIM", "period":"2036-2065"}).plot(
    ax=axs["H"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"ECOCLIM", "period":"2036-2065"}), axs["H"])
changes.sel({"method":"ECOCLIM", "period":"2071-2100"}).plot(
    ax=axs["I"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(robustness.sel({"method":"ECOCLIM", "period":"2071-2100"}), axs["I"])
# Add colorbars
fig.colorbar(
    mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'),
    cax=axs["J"],
    orientation='horizontal',
    label='Suitability',
)
cbbox = axs["J"].get_position()
axs["J"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.2, cbbox.y0, cbbox.width * 0.8, cbbox.height]
)
cbar = fig.colorbar(
    mpl.cm.ScalarMappable(norm=change_boundnorm, cmap='PiYG'),
    cax=axs["K"],
    orientation='horizontal',
    label='Change in Suitability',
)
cbbox = axs["K"].get_position()
axs["K"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.2, cbbox.y0, cbbox.width * 0.8, cbbox.height]
)
cbar.ax.tick_params(length=0, which="minor")
cbar.ax.set_xticks(np.arange(-0.4, 0.6, 0.2))
robustness_categories_lgd(axs["L"], loc='lower center', fontsize=10, frameon=False, ncol=2, bbox_to_anchor=(0.5, -1))
for ax in ["A","B","C","D","E","F","G","H","I","L"]:
    axs[ax].set_title("")
    axs[ax].axis('off')
plt.savefig(FIG_PATH / f'wheat_suitability_changes_robustness_raw.png', dpi=300)
plt.savefig(FIG_PATH / f'wheat_suitability_changes_robustness_raw.svg', dpi=300)
plt.show()

# ----------------------------------------------------------------------------- #
# PLOT UNCHANGED CLIMATE CRITERIA
anr = data['annual_rainfall_excess']
anr_changes = data['annual_rainfall_excess_change']
anr_robustness = data['annual_rainfall_excess_robustness_categories']
gdd = data['growing_degree_days']
gdd_changes = data['growing_degree_days_change']
gdd_robustness = data['growing_degree_days_robustness_categories']

fig = plt.figure(figsize=(12,9))
axs = fig.subplot_mosaic("ABC;DEF;GHI", height_ratios=[1,1,0.075])
# fig, axs = plt.subplots(2, 3, figsize=(12,8))
fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.05, hspace=0.1, wspace=0.0)
# annual_rainfall_excess
plt.text(0.5, 1.12, '1980-2009', ha='center', va='bottom', transform=axs["A"].transAxes, fontsize=12)
plt.text(0.5, 1.13, '2036-2065', ha='center', va='bottom', transform=axs["B"].transAxes, fontsize=12)
plt.text(0.5, 1.14, '2071-2100', ha='center', va='bottom', transform=axs["C"].transAxes, fontsize=12)
plt.text(0.01, 1.05, '(a) Annual Rainfall Excess', ha='left', va='bottom', transform=axs["A"].transAxes, fontsize=11)
anr.sel({"method":"CLIM1", "period":"historical"}).plot(
    ax=axs["A"], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
anr_changes.sel({"method":"CLIM1", "period":"2036-2065"}).plot(
    ax=axs["B"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(anr_robustness.sel({"method":"CLIM1", "period":"2036-2065"}), axs["B"])
anr_changes.sel({"method":"CLIM1", "period":"2071-2100"}).plot(
    ax=axs["C"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(anr_robustness.sel({"method":"CLIM1", "period":"2071-2100"}), axs["C"])

# growing_degree_days
plt.text(0.01, 1.05, '(b) Growing Degree Days', ha='left', va='bottom', transform=axs["D"].transAxes, fontsize=11)
gdd.sel({"method":"CLIM1", "period":"historical"}).plot(
    ax=axs["D"], cmap='cividis', norm=suitability_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
gdd_changes.sel({"method":"CLIM1", "period":"2036-2065"}).plot(
    ax=axs["E"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(gdd_robustness.sel({"method":"CLIM1", "period":"2036-2065"}), axs["E"])
gdd_changes.sel({"method":"CLIM1", "period":"2071-2100"}).plot(
    ax=axs["F"], cmap='PiYG', norm=change_boundnorm, add_colorbar=False, x="longitude", y="latitude"
)
plt_robustness_categories(gdd_robustness.sel({"method":"CLIM1", "period":"2071-2100"}), axs["F"])

# Add colorbars
fig.colorbar(
    mpl.cm.ScalarMappable(norm=suitability_boundnorm, cmap='cividis'),
    cax=axs["G"],
    orientation='horizontal',
    label='Suitability',
)
cbbox = axs["G"].get_position()
axs["G"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.2, cbbox.y0, cbbox.width * 0.8, cbbox.height]
)
cbar = fig.colorbar(
    mpl.cm.ScalarMappable(norm=change_boundnorm, cmap='PiYG'),
    cax=axs["H"],
    orientation='horizontal',
    label='Change in Suitability',
)
cbbox = axs["H"].get_position()
axs["H"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.2, cbbox.y0, cbbox.width * 0.8, cbbox.height]
)
cbar.ax.tick_params(length=0, which="minor")
cbar.ax.set_xticks(np.arange(-0.4, 0.6, 0.2))
robustness_categories_lgd(axs["I"], loc='lower center', fontsize=10, frameon=False, ncol=2, bbox_to_anchor=(0.5, -1))
for ax in ["A","B","C","D","E","F","I"]:
    axs[ax].set_title("")
    axs[ax].axis('off')
plt.savefig(FIG_PATH / f'wheat_anr_gdd_raw.png', dpi=300)
plt.savefig(FIG_PATH / f'wheat_anr_gdd_raw.svg', dpi=300)
# plt.show()
plt.close()

# ----------------------------------------------------------------------------- #
# OPEN PHENO DATA
from xclim.core.calendar import doy_to_days_since

# soil data for masking
soil = xr.open_dataset(INDICATORS_PATH / f'safran_soil-indicators.nc')
soil = soil["pro"]

def open_pheno(model, scenario) -> xr.DataArray:
    ds = []
    stages = [f"stage{i}" for i in range(1,6)]
    for s in stages:
        hist = xr.open_dataarray(INDICATORS_PATH / f'pheno/wheatLateEarly_{s}_{model}_historical_{res}.nc')
        proj = xr.open_dataarray(INDICATORS_PATH / f'pheno/wheatLateEarly_{s}_{model}_{scenario}_{res}.nc')
        ds.append(xr.concat([hist, proj], dim='time').assign_coords(stage=s))
    ds = xr.concat(ds, dim='stage')
    return ds

pheno = []
for model in clim_models:
    pheno.append(open_pheno(model, "rcp85").expand_dims({"model": [model]}))
pheno : xr.DataArray = xr.concat(pheno, dim='model')

pheno = [
    pheno.sel(time=slice("1976", "2005")).mean(dim=["model"]).assign_coords(period="1976-2005"),
    pheno.sel(time=slice("2036", "2065")).mean(dim=["model"]).assign_coords(period="2036-2065"),
    pheno.sel(time=slice("2071", "2100")).mean(dim=["model"]).assign_coords(period="2071-2100"),
]
pheno = xr.concat(pheno, dim='period')
pheno = pheno.where(soil.notnull())

# ----------------------------------------------------------------------------- #
# PLOT PHENOLOGY STAGES
fig = plt.figure(figsize=(12,15))
mosaic = "ABC;DEF;GHI;JKL;MNO;PQQ"
axs = fig.subplot_mosaic(mosaic, height_ratios=[1,1,1,1,1,0.075])
fig.subplots_adjust(left=0.05, right=0.95, top=0.94, bottom=0.05, hspace=0.1, wspace=0.3)
stages = ['(a) Emergence', '(b) Ear 1cm', '(c) Flag leaf', '(d) Anthesis', '(e) Maturity']
plt.text(0.5, 1.2, '1976-2005', ha='center', va='bottom', transform=axs["A"].transAxes, fontsize=12)
plt.text(0.5, 1.2, '2036-2065', ha='center', va='bottom', transform=axs["B"].transAxes, fontsize=12)
plt.text(0.5, 1.2, '2071-2100', ha='center', va='bottom', transform=axs["C"].transAxes, fontsize=12)
for i, stage in enumerate(stages):
    _data = pheno.sel(stage=f'stage{i+1}')
    hist = _data.sel(period='1976-2005').mean(dim='time')
    mid = _data.sel(period='2036-2065').mean(dim='time')
    end = _data.sel(period='2071-2100').mean(dim='time')
    plt.text(0.01, 1.05, stages[i], ha='left', va='bottom', transform=axs[mosaic.split(';')[i][0]].transAxes, fontsize=11)
    hist.plot(ax=axs[mosaic.split(';')[i][0]], vmin=0, vmax=365, add_colorbar=False)
    (mid - hist).plot(
        ax=axs[mosaic.split(';')[i][1]], norm=pheno_boundnorm, cmap='BrBG', add_colorbar=False
    )
    (end - hist).plot(
        ax=axs[mosaic.split(';')[i][2]], norm=pheno_boundnorm, cmap='BrBG', add_colorbar=False
    )
# Add colorbars
cbar = fig.colorbar(
    mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(vmin=0, vmax=365), cmap='viridis'),
    cax=axs['P'], orientation='horizontal', label='Day of Year'
)
cbbox = axs["P"].get_position()
axs["P"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.2, cbbox.y0, cbbox.width * 0.8, cbbox.height]
)

cbar = fig.colorbar(
    mpl.cm.ScalarMappable(norm=pheno_boundnorm, cmap='BrBG'),
    cax=axs['Q'], orientation='horizontal', label='Change in Days'
)
cbbox = axs["Q"].get_position()
axs["Q"].set_position(  # reduce size and center
    [cbbox.x0 + cbbox.width / 2 * 0.4, cbbox.y0, cbbox.width * 0.6, cbbox.height]
)

for ax in mosaic.replace(';','')[:-3]:
    axs[ax].set_title("")
    axs[ax].axis('off')
plt.savefig(FIG_PATH / f'wheat_phenology_stages_raw.svg', dpi=300)
plt.savefig(FIG_PATH / f'wheat_phenology_stages_raw.png', dpi=300)
# plt.show()
plt.close()

# PLOT PHENOLOGY STAGES AS VIOLIN PLOTS
# Convert day of year to days since October 1st
pheno = doy_to_days_since(pheno)
periods = ["2071-2100", "2036-2065", "1976-2005"]
data = {}
for stage in pheno.stage.values:
    data[stage] = []
    for period in periods:
        _data = pheno.sel(stage=stage, period=period).values.flatten()
        data[stage].append(_data[~np.isnan(_data)])

# Plot violin plots
mosaic = "ABC;DDD"
fig, axs = plt.subplot_mosaic(mosaic, height_ratios=[1, 0.15], width_ratios=[1,1,1], figsize=(12,5))
plt.subplots_adjust(left=0.08, right=0.95, top=0.9, bottom=0.0, hspace=0.25, wspace=0.05)
# WFF
plt.text(0, 1.025, "(a) Winter Frost Frequency", ha='left', va='bottom', transform=axs["A"].transAxes, fontsize=13)
axs["A"].violinplot(data['stage1'], widths=0.6, showextrema=False, vert=False, showmedians=True)
axs["A"].violinplot(data['stage2'], widths=0.6, showextrema=False, vert=False, showmedians=True)
axs["A"].plot([92, 92], [0.5, 3.5], '--', color='tab:blue')
plt.text(92, 3.55, '01-01', ha='center', va='bottom', transform=axs["A"].transData, fontsize=11)
axs["A"].plot([151, 151], [0.5, 3.5], '--', color='tab:orange')
plt.text(151, 3.55, '03-01', ha='center', va='bottom', transform=axs["A"].transData, fontsize=11)
axs["A"].set_xlim(0, 250)
axs["A"].set_ylim(0.25, 3.75)
axs["A"].set_yticks([1,2,3], labels=periods, fontsize=11)

# GFF
plt.text(0, 1.025, "(b) Growth Frost Frequency", ha='left', va='bottom', transform=axs["B"].transAxes, fontsize=13)
axs["B"].violinplot(data['stage2'], widths=0.6, showextrema=False, vert=False, showmedians=True)
axs["B"].violinplot(data['stage3'], widths=0.6, showextrema=False, vert=False, showmedians=True)
axs["B"].plot([165, 165], [0.5, 3.5], "--", color='tab:blue')
plt.text(165, 3.55, '03-15', ha='center', va='bottom', transform=axs["B"].transData, fontsize=11)
axs["B"].plot([226, 226], [0.5, 3.5], "--", color='tab:orange')
plt.text(226, 3.55, '05-15', ha='center', va='bottom', transform=axs["B"].transData, fontsize=11)
axs["B"].set_xlim(125, 275)
axs["B"].set_xlabel('Day since 10-01', fontsize=11)
axs["B"].set_ylim(0.25, 3.75)
axs["B"].set_yticks([1,2,3], labels=["" for p in periods])


# # FHF
plt.text(0, 1.025, "(c) Flowering Heat Frequency", ha='left', va='bottom', transform=axs["C"].transAxes, fontsize=13)
axs["C"].violinplot(
    [arr - 30 for arr in data['stage4']], widths=0.6, showextrema=False, vert=False, showmedians=True
)
axs["C"].violinplot(
    [arr + 30 for arr in data['stage4']], widths=0.6, showextrema=False, vert=False, showmedians=True
)
axs["C"].plot([212, 212], [0.5, 3.5], "--", color='tab:blue')
plt.text(212, 3.55, '05-01', ha='center', va='bottom', transform=axs["C"].transData, fontsize=11)
axs["C"].plot([272, 272], [0.5, 3.5], "--", color='tab:orange')
plt.text(272, 3.55, '06-30', ha='center', va='bottom', transform=axs["C"].transData, fontsize=11)
axs["C"].set_xlim(150, 325)
axs["C"].set_ylim(0.25, 3.75)
axs["C"].set_yticks([1,2,3], labels=["" for p in periods])

# # # Add legend
axs["D"].axis('off')
axs["D"].set_xlim(0, 1)
axs["D"].set_ylim(0.5, 1.5)
parts = axs["D"].violinplot(
    np.random.normal(loc=0.05, scale=0.01, size=(1000,)), widths=0.6, showextrema=False, vert=False, showmedians=True
)
parts['bodies'][0].set_facecolor('darkgray')
parts['cmedians'].set_color('black')
axs["D"].text(0.09, 0.2, 'Probability distribution\nof phenological stages', ha='left', va='bottom', transform=axs["D"].transAxes, fontsize=11)
axs["D"].plot([0.28, 0.315], [1, 1], '--', color='black')
axs["D"].text(0.32, 0.5, 'Fixed period bounds', ha='left', va='center', transform=axs["D"].transAxes, fontsize=11)
axs["D"].add_patch(mpl.patches.Rectangle((0.49, 0.85), 0.035, 0.3, facecolor='tab:blue', alpha=0.5))
axs["D"].text(0.53, 0.5, 'Start of computation period', ha='left', va='center', transform=axs["D"].transAxes, fontsize=11)
axs["D"].add_patch(mpl.patches.Rectangle((0.76, 0.85), 0.035, 0.3, facecolor='tab:orange', alpha=0.5))
axs["D"].text(0.8, 0.5, 'End of computation period', ha='left', va='center', transform=axs["D"].transAxes, fontsize=11)

plt.savefig(FIG_PATH / f'indicator_computation_periods.png', dpi=600)
# plt.show()
plt.close()
