
import geopandas as gpd
import pandas as pd
import pytest

from shapely.geometry import Point, box

from berlin_day_planner.data_preparation.infrastructure.spatial import (
    assign_area,
)

from berlin_day_planner.data_preparation.infrastructure.spatial import (
    find_nearby_named_pairs,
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

@pytest.fixture
def nearby_points():
    """Create named and unnamed POIs at different distances."""
    return gpd.GeoDataFrame(
        {
            "name": [
                "Cafe A",
                "Cafe A",
                "Museum B",
                "Cafe C",
                None,
            ]
        },
        geometry=[
            Point(13.44000, 52.48),
            Point(13.44001, 52.48),
            Point(13.44002, 52.48),
            Point(13.45000, 52.48),
            Point(13.44003, 52.48),
        ],
        crs="EPSG:4326",
    )


def test_find_nearby_named_pairs(nearby_points):
    result = find_nearby_named_pairs(
        nearby_points,
        crs_metric="EPSG:25833",
        distance_m=10,
    )

    actual = sorted(
        result.itertuples(index=False, name=None)
    )

    assert actual == [
        ("Cafe A", "Cafe A"),
        ("Cafe A", "Museum B"),
        ("Cafe A", "Museum B"),
    ]


def test_find_nearby_named_pairs_returns_plain_dataframe(
    nearby_points,
):
    result = find_nearby_named_pairs(
        nearby_points,
        crs_metric="EPSG:25833",
        distance_m=10,
    )

    assert isinstance(result, pd.DataFrame)
    assert not isinstance(result, gpd.GeoDataFrame)
    assert result.columns.tolist() == [
        "name_left",
        "name_right",
    ]


def test_find_nearby_named_pairs_uses_distance(
    nearby_points,
):
    result = find_nearby_named_pairs(
        nearby_points,
        crs_metric="EPSG:25833",
        distance_m=0.1,
    )

    assert result.empty


def test_find_nearby_named_pairs_empty_dataset(
    nearby_points,
):
    result = find_nearby_named_pairs(
        nearby_points.iloc[0:0],
        crs_metric="EPSG:25833",
        distance_m=10,
    )

    assert result.empty
