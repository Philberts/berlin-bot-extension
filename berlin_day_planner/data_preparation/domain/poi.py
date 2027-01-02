"""Domain model for OpenStreetMap points of interest."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class POI:
    """Represent an immutable OpenStreetMap point of interest."""

    osm_type: str
    osm_id: str
    name: str
    kind: str
    lat: float
    lon: float

    @classmethod
    def create(
        cls,
        osm_type: str,
        osm_id: str,
        name: str | None,
        kind: str | None,
        lat: float,
        lon: float,
    ) -> Self:
        """Create a POI applying domain rules for missing attributes."""
        return cls(
            osm_type=osm_type,
            osm_id=osm_id,
            name=name if name is not None else "Unnamed place",
            kind=kind if kind is not None else "",
            lat=lat,
            lon=lon,
        )

    @property
    def place_id(self) -> str:
        """Return the unique OSM object identifier."""
        return f"{self.osm_type}:{self.osm_id}"
