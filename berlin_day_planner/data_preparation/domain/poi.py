"""Domain model for OpenStreetMap points of interest."""

from dataclasses import dataclass


@dataclass(frozen=True)
class POI:
    """Represent an immutable OpenStreetMap point of interest."""

    osm_type: str
    osm_id: str
    name: str
    kind: str
    lat: float
    lon: float

    @property
    def place_id(self) -> str:
        """Return the unique OSM object identifier."""
        return f"{self.osm_type}:{self.osm_id}"
