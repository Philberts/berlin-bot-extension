
import geopandas as gpd
import pandas as pd
import pytest

from shapely.geometry import Point, box

from berlin_day_planner.data_preparation.infrastructure.spatial import (
    assign_area,
)


@pytest.fixture
def areas():
    """Create two overlapping geographical areas."""
    return gpd.GeoDataFrame(
        {"Bezirk": ["Area A", "Area B"]},
        geometry=[
            box(0, 0, 3, 3),
            box(2, 0, 4, 3)
        ],
        crs="EPSG:4326"
    )


@pytest.fixture
def points():
    """Create POIs covering different spatial scenarios."""
    return gpd.GeoDataFrame(
        {"name": ["P1", "P2", "P3", "P4", "P5"]},
        geometry=[
            Point(1, 1),
            Point(3.5, 1),
            Point(2.5, 2),
            Point(5, 2),
            Point(0, 2)
        ],
        crs="EPSG:4326"
    )


def test_assign_area_matches_points(points, areas):
    result = assign_area(points, areas, "Bezirk")

    assert result.loc[0, "Bezirk"] == "Area A"
    assert result.loc[1, "Bezirk"] == "Area B"


def test_assign_area_preserves_unmatched_points(points, areas):
    result = assign_area(points, areas, "Bezirk")

    assert "P4" in result["name"].values
    assert pd.isna(result.loc[3, "Bezirk"])


def test_assign_area_removes_duplicate_matches(points, areas):
    result = assign_area(points, areas, "Bezirk")

    assert len(result) == len(points)
    assert result.index.is_unique
    assert result.loc[2, "Bezirk"] in {"Area A", "Area B"}


def test_assign_area_removes_join_column(points, areas):
    result = assign_area(points, areas, "Bezirk")

    assert "index_right" not in result.columns


def test_assign_area_boundary_point(points, areas):
    result = assign_area(points, areas, "Bezirk")

    assert pd.isna(result.loc[4, "Bezirk"])
