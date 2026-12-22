"""Adapt geographical data for domain quality reporting."""

import geopandas as gpd
import pandas as pd

from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)
from berlin_day_planner.data_preparation.infrastructure.spatial import (
    find_nearby_named_pairs,
)


def generate_quality_report(
    gdf_points: gpd.GeoDataFrame,
    gdf_areas: gpd.GeoDataFrame,
    subcat: str | None = None,
    *,
    crs_metric: str,
    dup_distance_m: float,
    berlin_lat: tuple[float, float],
    berlin_lon: tuple[float, float],
) -> QualityReport:
    """Convert geographical data into inputs for quality reporting."""

    nearby_pairs = find_nearby_named_pairs(
        gdf_points,
        crs_metric=crs_metric,
        distance_m=dup_distance_m,
    )

    points = pd.DataFrame(
        gdf_points.drop(columns=gdf_points.geometry.name)
    ).copy()

    points["lat"] = gdf_points.geometry.y
    points["lon"] = gdf_points.geometry.x

    areas = pd.DataFrame(gdf_areas[["PLZ"]])

    return QualityReport.generate(
        points,
        areas,
        subcat,
        nearby_pairs=nearby_pairs,
        dup_distance_m=dup_distance_m,
        berlin_lat=berlin_lat,
        berlin_lon=berlin_lon,
    )