"""Current choice in the sidebar (Glossary: Map Selection)."""

from dataclasses import dataclass


AREA_KEYS = ("PLZ", "Bezirk")


@dataclass(frozen=True)
class MapSelection:
    """Value object: User's selection for the map."""

    source_label: str                    # e.g. "LGBTQ+ places"
    area_key: str                        # "PLZ" or "Bezirk"
    category: str = "All"                # e.g. "bar", "All" = no filter

    def __post_init__(self) -> None:
        if self.area_key not in AREA_KEYS:
            raise ValueError("Unknown area key: " + str(self.area_key))
