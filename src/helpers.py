"""Helpers functions."""

import xarray as xr
from xclim.indicators.atmos._temperature import TempWithIndexing
from xclim import indices

def frequency_to_year_with_event(
    data: xr.DataArray | xr.Dataset,
    n: int = 3,
    min_n: int | None = None,
) -> xr.DataArray:
    if min_n is None:
        min_n = n

    out = data.clip(max=1, keep_attrs=False).rolling(time=n, min_periods=min_n).sum()
    out.name = f"{data.name.replace('_frequency', '')}_yr_frequency"
    return out.assign_attrs(
        units=f'yrs/{n}yrs',
        long_name=f"Number of years experiencing at last one event of '{data.name.replace('_frequency', '')}' in a window of {n} year(s)",
        description=f"Number of years experiencing at last one event of '{data.name.replace('_frequency', '')}' in a window of {n} year(s).",
        event = data.name,
        event_description= data.attrs.get('description', '')
    )


hot_spell_frequency_indexing = TempWithIndexing(
    title="Hot spell frequency indexed",
    identifier="hot_spell_frequency_index",
    long_name="Number of hot periods of {window} day(s) or more, during which the temperature on a "
    "window of {window} day(s) is above {thresh}.",
    description="The {freq} number of hot periods of {window} day(s) or more, during which the temperature on a "
    "window of {window} day(s) is above {thresh}.",
    abstract="The frequency of hot periods of `N` days or more, during which the temperature "
    "over a given time window of days is above a given threshold.",
    units="",
    cell_methods="",
    compute=indices.hot_spell_frequency,
)