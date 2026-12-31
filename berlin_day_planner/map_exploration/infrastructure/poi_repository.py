"""PoiRepository Adapter on prepared sources of data_preparation."""

from collections.abc import Callable, Mapping
from pathlib import Path

import geopandas as gpd
import pandas as pd

from berlin_day_planner.map_exploration.application.ports import (
    SourceNotAvailableError,
    UnknownSourceError,
)


class PreparedSourcePoiRepository:
    """Provides POIs and areas from prepared geographical data."""

    def __init__(
        self,
        prepare_source: Callable,
        load_areas: Callable[[str], gpd.GeoDataFrame],
        sources: Mapping[str, dict],
        data_dir: str | Path,
    ) -> None:
        self._prepare_source = prepare_source
        self._load_areas = load_areas
        self._sources = sources
        self._data_dir = Path(data_dir)
        self._prepared_sources = {}

    def get_prepared_source(self, source_label: str):
        """Return a prepared source, preparing it only once per repository."""

        if source_label not in self._sources:
            raise UnknownSourceError("Unknown data source: " + source_label)

        if not (self._data_dir / self._sources[source_label]["file"]).exists():
            raise SourceNotAvailableError("No data for source: " + source_label)

        if source_label not in self._prepared_sources:
            self._prepared_sources[source_label] = self._prepare_source(
                source_label
            )

        return self._prepared_sources[source_label]

    def get_pois(self, source_label: str) -> pd.DataFrame:
        """Return POIs without their geometry column."""

        prepared = self.get_prepared_source(source_label)
        return pd.DataFrame(prepared.points.drop(columns="geometry"))

    def get_areas(self, area_key: str) -> pd.DataFrame:
        """Return the selected geographical area data."""

        return pd.DataFrame(self._load_areas(area_key)[[area_key]])

    def get_quality_report(self, source_label: str):
        """Return the quality report for one prepared data source."""

        prepared = self.get_prepared_source(source_label)
        return prepared.quality
