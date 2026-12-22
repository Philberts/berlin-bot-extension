"""Coordinate the preparation of OSM data sources."""

import pandas as pd

from berlin_day_planner.data_preparation.infrastructure.data_loader import (
    load_osm_points,
    load_areas,
)
from berlin_day_planner.data_preparation.infrastructure.spatial import assign_area
from berlin_day_planner.data_preparation.infrastructure.quality_report_adapter import (
    generate_quality_report,
)
from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.data_preparation.infrastructure.prepared_source import (
    PreparedSource,
)


class DataPreparator:
    """Load and prepare OSM data for other bounded contexts."""

    def __init__(self, config: dict):
        self._config = config

    def load_points(self, source_label: str):
        """Load the OSM points of the selected data source."""
        source = self._config["sources"][source_label]

        return load_osm_points(
            source["file"],
            data_dir=self._config["data_dir"],
            crs_geo=self._config["crs_geo"],
        )

    def load_pois(self, source_label: str) -> list[POI]:
        """Load a data source as a list of POI domain objects."""
        points = self.load_points(source_label)

        pois = []

        for row in points.itertuples(index=False):
            kind = getattr(row, "kind", None)
            poi = POI(
                osm_type=str(row.osm_type),
                osm_id=str(row.osm_id),
                name=str(row.name) if pd.notna(row.name) else "Unnamed place",
                kind=str(kind) if pd.notna(kind) else "",
                lat=float(row.lat),
                lon=float(row.lon),
            )

            pois.append(poi)

        return pois

    def prepare_source(self, source_label: str) -> PreparedSource:
        """Load points, assign geographical areas and check data quality."""
        source = self._config["sources"][source_label]

        plz = load_areas(
            self._config["file_plz"],
            "PLZ",
            data_dir=self._config["data_dir"],
            crs_geo=self._config["crs_geo"],
        )

        districts = load_areas(
            self._config["file_dis"],
            "Bezirk",
            data_dir=self._config["data_dir"],
            crs_geo=self._config["crs_geo"],
        )

        points = self.load_points(source_label)

        points = assign_area(points, plz, "PLZ")
        points = assign_area(points, districts, "Bezirk")

        quality = generate_quality_report(
            points,
            plz,
            source["subcat"],
            crs_metric=self._config["crs_metric"],
            dup_distance_m=self._config["dup_distance_m"],
            berlin_lat=self._config["berlin_lat"],
            berlin_lon=self._config["berlin_lon"],
        )

        return PreparedSource(
            points=points,
            plz=plz,
            districts=districts,
            quality=quality,
        )
