from typing import Protocol
import pandas as pd

class SourceNotAvailableError(Exception):
    """Data of source is missing"""

class UnknownSourceError(Exception):
    """Source label is not configured"""

class PoiRepository(Protocol):
    """Gives the use case the POIs and areas of the prepared data, without geometry."""
    def get_pois(self, source_label: str) -> pd.DataFrame:
        """POIs of one source: name, tags, lat, lon, PLZ, Bezirk.
        Raises UnknownSourceError or SourceNotAvailableError."""
        ...
    def get_areas(self, area_key: str) -> pd.DataFrame:
        """All areas of one unit, one column <area_key> ("PLZ" or "Bezirk")."""
        ...

    def get_quality_report(self, source_label: str):
        """Return the quality report for one prepared data source."""
        ...