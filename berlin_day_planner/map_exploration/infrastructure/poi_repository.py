"""PoiRepository Adapter on prepared sources of data_preparation"""

from collections.abc import Callable, Mapping
from pathlib import Path

import geopandas as gpd
import pandas as pd

from berlin_day_planner.map_exploration.application.ports import (
    SourceNotAvailableError,
    UnknownSourceError,
)


class PreparedSourcePoiRepository:
    """Implements PoiRepository: turns the prepared GeoDataFrames into plain DataFrames.
    The only place in map exploration that touches GeoPandas
    """

    def __init__(self, prepare_source: Callable, load_areas: Callable[[str], gpd.GeoDataFrame],
                 sources: Mapping[str, dict], data_dir: str | Path) -> None:
        self._prepare_source = prepare_source
        self._load_areas = load_areas
        self._sources = sources
        self._data_dir = Path(data_dir)

    def get_pois(self, source_label: str) -> pd.DataFrame:
        if source_label not in self._sources:
            raise UnknownSourceError("Unknown data source: " + source_label)
        if not (self._data_dir / self._sources[source_label]["file"]).exists():
            raise SourceNotAvailableError("No data for source: " + source_label)

        pois = self._prepare_source(source_label).points
        return pd.DataFrame(pois.drop(columns="geometry"))

    def get_areas(self, area_key: str) -> pd.DataFrame:
        return pd.DataFrame(self._load_areas(area_key)[[area_key]])