"""Result of preparing an OSM data source."""

from dataclasses import dataclass

import geopandas as gpd

from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)


@dataclass(eq=False)
class PreparedSource:
    """Transfer prepared geographical data and quality metrics."""

    points: gpd.GeoDataFrame
    plz: gpd.GeoDataFrame
    districts: gpd.GeoDataFrame
    quality: QualityReport
