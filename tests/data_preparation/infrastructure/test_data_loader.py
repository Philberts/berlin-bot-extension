import geopandas as gpd
import pytest

from berlin_day_planner.data_preparation.infrastructure.data_loader import (
    load_osm_points,
    load_areas,
)


@pytest.fixture
def osm_csv(tmp_path):
    """Create a small temporary OSM dataset."""
    datasets = tmp_path / "custom_data"
    datasets.mkdir()

    file = datasets / "osm_test.csv"

    file.write_text(
        "name;lat;lon;addr:postcode\n"
        "Museum A;52.52;13.40;01234\n"
        "Cafe B;52.49;13.42;12043\n"
        "Museum C;;13.38;10115\n"
        "Cafe D;52.50;;10999\n",
        encoding="utf-8"
    )

    return file


def test_load_osm_points_returns_geodataframe(osm_csv):
    result = load_osm_points(
        osm_csv.name,
        data_dir=osm_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert isinstance(result, gpd.GeoDataFrame)
    assert result.crs.to_epsg() == 4326


def test_load_osm_points_coordinates(osm_csv):
    result = load_osm_points(
        osm_csv.name,
        data_dir=osm_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert result.geometry.iloc[0].x == pytest.approx(13.40)
    assert result.geometry.iloc[0].y == pytest.approx(52.52)


def test_load_osm_points_missing_coordinates(osm_csv):
    result = load_osm_points(
        osm_csv.name,
        data_dir=osm_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert len(result) == 2
    assert result["name"].tolist() == ["Museum A", "Cafe B"]


def test_load_osm_points_preserves_postcode(osm_csv):
    result = load_osm_points(
        osm_csv.name,
        data_dir=osm_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert result["addr:postcode"].iloc[0] == "01234"

@pytest.fixture
def areas_csv(tmp_path):
    """Create a small temporary geographical dataset."""
    datasets = tmp_path / "custom_data"
    datasets.mkdir()

    file = datasets / "areas_test.csv"

    file.write_text(
        "PLZ;Bezirk;geometry\n"
        "12043;Neukoelln;POLYGON ((0 0, 1 0, 1 1, 0 1, 0 0))\n"
        "12043;Neukoelln;POLYGON ((1 0, 2 0, 2 1, 1 1, 1 0))\n"
        "10999;Kreuzberg;POLYGON ((0 1, 1 1, 1 2, 0 2, 0 1))\n",
        encoding="utf-8"
    )

    return file


def test_load_areas_returns_geodataframe(areas_csv):
    result = load_areas(
        areas_csv.name,
        "PLZ",
        data_dir=areas_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert isinstance(result, gpd.GeoDataFrame)
    assert result.crs.to_epsg() == 4326


def test_load_areas_dissolves_polygons(areas_csv):
    result = load_areas(
        areas_csv.name,
        "PLZ",
        data_dir=areas_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert len(result) == 2

    area = result.loc[result["PLZ"] == 12043, "geometry"].iloc[0]

    assert area.geom_type == "Polygon"
    assert area.bounds == pytest.approx((0, 0, 2, 1))


def test_load_areas_returns_expected_columns(areas_csv):
    result = load_areas(
        areas_csv.name,
        "PLZ",
        data_dir=areas_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert result.columns.tolist() == ["PLZ", "geometry"]


def test_load_areas_supports_districts(areas_csv):
    result = load_areas(
        areas_csv.name,
        "Bezirk",
        data_dir=areas_csv.parent,
        crs_geo="EPSG:4326",
    )

    assert len(result) == 2
    assert set(result["Bezirk"]) == {"Neukoelln", "Kreuzberg"}


def test_load_osm_points_uses_configured_crs(osm_csv):
    result = load_osm_points(
        osm_csv.name,
        data_dir=osm_csv.parent,
        crs_geo="EPSG:4258",
    )

    assert result.crs.to_epsg() == 4258


def test_load_areas_uses_configured_crs(areas_csv):
    result = load_areas(
        areas_csv.name,
        "PLZ",
        data_dir=areas_csv.parent,
        crs_geo="EPSG:4258",
    )

    assert result.crs.to_epsg() == 4258
