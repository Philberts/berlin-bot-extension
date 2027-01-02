"""Application ports for data preparation."""

from typing import Protocol

from berlin_day_planner.data_preparation.domain.poi import POI


class PoiSource(Protocol):
    """Provide POI domain objects for a selected data source."""

    def load_pois(self, source_label: str) -> list[POI]:
        """Return the POIs belonging to the requested source.

        Returns an empty list if the source contains no POIs.

        Raises:
            KeyError: If the source label is unknown.
        """
        ...
