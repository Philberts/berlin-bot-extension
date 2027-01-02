"""In-memory POI source for testing and development."""

from collections.abc import Mapping, Sequence

from berlin_day_planner.data_preparation.domain.poi import POI


class FakePoiSource:
    """Provide POI objects without accessing external data sources.

    Implements the PoiSource protocol using hand-made POIs
    stored in memory.
    """

    def __init__(
        self,
        sources: Mapping[str, Sequence[POI]],
    ) -> None:
        """Store independent copies of the supplied POI collections."""
        self._sources = {
            label: list(pois)
            for label, pois in sources.items()
        }

    def load_pois(self, source_label: str) -> list[POI]:
        """Return a copy of the POIs for the requested source.

        Raises:
            KeyError: If the source label is unknown.
        """
        return self._sources[source_label].copy()
