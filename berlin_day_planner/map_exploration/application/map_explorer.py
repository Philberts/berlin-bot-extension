"""Use case: apply a Map Selection to the POIs of one data source."""

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd

from berlin_day_planner.map_exploration.application.ports import (
    PoiRepository,
    UnknownSourceError,
)
from berlin_day_planner.map_exploration.domain.filters import (
    category_options,
    filter_category,
)
from berlin_day_planner.map_exploration.domain.indicator import (
    Indicator,
    calculate_indicator,
)
from berlin_day_planner.map_exploration.domain.lgbtq import is_lgbtq_positive
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.domain.poi_details import poi_details


@dataclass(frozen=True)
class ExplorationResult:
    """Everything the UI and Chat Assistant need for one selection."""

    selection: MapSelection
    pois: pd.DataFrame                # POIs after the category filter: no geometry
    indicator: Indicator              # POIs per area
    details: pd.DataFrame             # POI list for the table and the popups

    @property
    def has_pois(self) -> bool:
        """False if no POI matches the selection"""
        return not self.pois.empty


class MapExplorer:
    """Application service: filter, count per area and build POI details.
    Gets its data through the PoiRepository port.
    """

    def __init__(self, repository: PoiRepository, category_columns: Mapping[str, str]) -> None:
        self._repository = repository
        self._category_columns = category_columns   # {"LGBTQ+ places": "kind", ...} from config, given by main.py

    def category_options(self, source_label: str, n: int = 10) -> list[str]:
        """The n most frequent categories of a source, for the category menu."""
        column = self._category_column(source_label)
        return category_options(self._repository.get_pois(source_label), column, n)

    def explore(self, selection: MapSelection) -> ExplorationResult:
        """Apply the selection: filter, mark LGBTQ+ positive POIs, count per area, build POI details."""
        column = self._category_column(selection.source_label)
        points = self._repository.get_pois(selection.source_label)

        pois = filter_category(points, column, selection.category)
        pois = pois.assign(lgbtq_positive=is_lgbtq_positive(pois))

        indicator = calculate_indicator(
            pois, self._repository.get_areas(selection.area_key), selection.area_key
        )

        details = poi_details(pois, column, selection.area_key)

        return ExplorationResult(
            selection=selection,
            pois=pois,
            indicator=indicator,
            details=details,
        )

    def _category_column(self, source_label: str) -> str:
        """The column of the category filter; UnknownSourceError for a source that is not configured."""
        if source_label not in self._category_columns:
            raise UnknownSourceError("Unknown data source: " + str(source_label))
        return self._category_columns[source_label]

    def quality_report(self, source_label: str):
        """Return the data quality report for the selected source."""

        return self._repository.get_quality_report(source_label)