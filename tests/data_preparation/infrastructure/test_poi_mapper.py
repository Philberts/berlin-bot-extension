"""Tests for converting tabular data into POI domain objects."""

import geopandas as gpd
import pandas as pd
import pytest

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.data_preparation.infrastructure.poi_mapper import (
    to_pois,
)


@pytest.fixture
def points():
    """Create sample POIs without geometry or place_id columns."""
    return pd.DataFrame(
        {
            "osm_type": ["node", "way", "node"],
            "osm_id": [12345, 12345, 67890],
            "name": ["Museum A", "Cafe B", "Park C"],
            "kind": ["museum", "cafe", "park"],
            "lat": [52.50, 52.51, 52.52],
            "lon": [13.40, 13.41, 13.42],
        }
    )


def test_to_pois_returns_poi_objects(points):
    result = to_pois(points)

    assert isinstance(result, list)
    assert len(result) == 3
    assert all(isinstance(poi, POI) for poi in result)


def test_to_pois_accepts_geodataframe(points):
    geo_points = gpd.GeoDataFrame(
        points,
        geometry=gpd.points_from_xy(points["lon"], points["lat"]),
        crs="EPSG:4326",
    )

    result = to_pois(geo_points)

    assert result == to_pois(points)


def test_to_pois_preserves_attributes(points):
    result = to_pois(points)

    assert result[0] == POI(
        osm_type="node",
        osm_id="12345",
        name="Museum A",
        kind="museum",
        lat=52.50,
        lon=13.40,
    )


def test_to_pois_preserves_composite_identity(points):
    result = to_pois(points)

    assert result[0].place_id == "node:12345"
    assert result[1].place_id == "way:12345"
    assert result[0].place_id != result[1].place_id


def test_to_pois_handles_missing_names(points):
    points.loc[0, "name"] = None
    points.loc[1, "name"] = pd.NA

    result = to_pois(points)

    assert result[0].name == "Unnamed place"
    assert result[1].name == "Unnamed place"
    assert result[2].name == "Park C"


def test_to_pois_handles_missing_kinds(points):
    points.loc[0, "kind"] = None
    points.loc[1, "kind"] = pd.NA

    result = to_pois(points)

    assert result[0].kind == ""
    assert result[1].kind == ""
    assert result[2].kind == "park"


def test_to_pois_handles_missing_kind_column(points):
    points = points.drop(columns="kind")

    result = to_pois(points)

    assert len(result) == 3
    assert all(poi.kind == "" for poi in result)


def test_to_pois_returns_empty_list_for_empty_dataframe(points):
    empty_points = points.iloc[0:0]

    assert to_pois(empty_points) == []


def test_to_pois_preserves_input_order(points):
    reordered = points.iloc[[2, 0, 1]]

    result = to_pois(reordered)

    assert [poi.name for poi in result] == [
        "Park C",
        "Museum A",
        "Cafe B",
    ]


def test_to_pois_does_not_modify_input(points):
    original = points.copy(deep=True)

    to_pois(points)

    pd.testing.assert_frame_equal(points, original)


def test_to_pois_requires_no_geometry_or_place_id(points):
    assert "geometry" not in points.columns
    assert "place_id" not in points.columns

    result = to_pois(points)

    assert [poi.place_id for poi in result] == [
        "node:12345",
        "way:12345",
        "node:67890",
    ]
