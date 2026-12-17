"""Coordinate filtering, counting and POI details for one data source."""

from dataclasses import dataclass

import geopandas as gpd
import pandas as pd

from berlin_day_planner.map_exploration.domain.filters import (
    category_options,
    filter_category,
)
from berlin_day_planner.map_exploration.domain.indicator import (
    Indicator,
    calculate_indicator,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.domain.poi_details import poi_details


@dataclass(frozen=True)
class ExplorationResult:
    """Everything the UI and Chat Assistant need for one selection."""

    selection: MapSelection
    pois: gpd.GeoDataFrame            # POIs after the category filter
    indicator: Indicator              # POIs per area
    details: pd.DataFrame             # POI list for the table and the popups


class MapExplorer:
    """Application service for one prepared data source.
    Gets its data from data_preparation.
    """

    def __init__(self, points, plz, districts, category_column):
        self._points = points
        self._areas = {"PLZ": plz, "Bezirk": districts}
        self._category_column = category_column

    def category_options(self, n: int = 10) -> list[str]:
        """The n most frequent categories, for the category menu."""
        return category_options(self._points, self._category_column, n)

    def explore(self, selection: MapSelection) -> ExplorationResult:
        """Apply the selection: filter, count per area, build POI details."""
        pois = filter_category(
            self._points, self._category_column, selection.category
        )

        indicator = calculate_indicator(
            pois, self._areas[selection.area_key], selection.area_key
        )

        details = poi_details(
            pois, self._category_column, selection.area_key
        )

        return ExplorationResult(
            selection=selection,
            pois=pois,
            indicator=indicator,
            details=details,
        )
