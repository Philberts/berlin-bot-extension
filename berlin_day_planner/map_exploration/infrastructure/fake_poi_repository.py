"""In-memory PoiRepository with hand-made data, for tests and development without data files."""

import pandas as pd

from collections.abc import Iterable

from berlin_day_planner.map_exploration.application.ports import (
    SourceNotAvailableError,
    UnknownSourceError,
)


def sample_pois() -> pd.DataFrame:
    """Four POIs with PLZ and Bezirk already assigned. The last one lies outside all areas."""
    return pd.DataFrame({
        "osm_type": ["node", "node", "way", "node"],
        "osm_id": ["1", "2", "3", "4"],
        "name": ["Bar A", "Cafe <B>", None, "Far away"],
        "kind": ["bar", "cafe;bar", "museum", "bar"],
        "opening_hours": ["Mo-Fr 18:00-02:00", None, "Tu-Su 10:00-18:00", None],
        "wheelchair": ["yes", "no", None, None],
        "lgbtq": ["primary", "welcome", None, "primary"],
        "PLZ": [10999, 10999, 10999, None],
        "Bezirk": ["Friedrichshain-Kreuzberg"] * 3 + [None],
        "lat": [52.50, 52.501, 52.495, 53.00],
        "lon": [13.42, 13.421, 13.415, 14.00],
    })


def sample_areas() -> dict[str, pd.DataFrame]:
    """Two PLZ areas (12043 has no POIs) and one district."""
    return {
        "PLZ": pd.DataFrame({"PLZ": [10999, 12043]}),
        "Bezirk": pd.DataFrame({"Bezirk": ["Friedrichshain-Kreuzberg"]}),
    }


class FakePoiRepository:
    """Implements PoiRepository with data held in memory.

    pois:        {source_label: DataFrame}; a label that is not in it is unknown
    unavailable: source labels that are configured but have no data (not downloaded)
    """

    def __init__(self, pois: dict[str, pd.DataFrame] | None = None,
                 areas: dict[str, pd.DataFrame] | None = None, unavailable: Iterable[str]=(),) -> None:
        self._pois = pois if pois is not None else {"LGBTQ+ places": sample_pois()}
        self._areas = areas if areas is not None else sample_areas()
        self._unavailable = set(unavailable)

    def get_pois(self, source_label: str) -> pd.DataFrame:
        if source_label in self._unavailable:
            raise SourceNotAvailableError("No data for source: " + source_label)
        if source_label not in self._pois:
            raise UnknownSourceError("Unknown data source: " + source_label)
        return self._pois[source_label].copy()

    def get_areas(self, area_key: str) -> pd.DataFrame:
        return self._areas[area_key].copy()
