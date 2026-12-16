
"""Coordinate the preparation of OSM data sources."""

from berlin_day_planner.data_preparation.infrastructure.data_loader import (
    load_osm_points,
    load_areas,
)
from berlin_day_planner.data_preparation.domain.spatial import assign_area
from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)


class DataPreparator:
    """Load and prepare OSM data for other bounded contexts."""

    def __init__(self, config: dict):
        self._config = config

    def load_points(self, source_label: str):
        """Load the OSM points of the selected data source."""
        source = self._config["sources"][source_label]

        return load_osm_points(source["file"])

    def prepare_source(self, source_label: str):
        """Load points, assign geographical areas and check data quality."""
        source = self._config["sources"][source_label]

        plz = load_areas(self._config["file_plz"], "PLZ")
        districts = load_areas(self._config["file_dis"], "Bezirk")

        points = self.load_points(source_label)

        points = assign_area(points, plz, "PLZ")
        points = assign_area(points, districts, "Bezirk")

        quality = QualityReport.generate(
            points, plz, source["subcat"]
        )

        return points, plz, districts, quality.to_dataframe()
