import geopandas as gpd
import pytest

from core.methods import load_areas
from berlin_day_planner.data_preparation.infrastructure.data_loader import (
    load_osm_points,
)


@pytest.fixture
def osm_csv(tmp_path, monkeypatch):
    """Create a small temporary OSM dataset."""
    datasets = tmp_path / "datasets"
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

    monkeypatch.chdir(tmp_path)

    return file.name


def test_load_osm_points_returns_geodataframe(osm_csv):
    result = load_osm_points(osm_csv)

    assert isinstance(result, gpd.GeoDataFrame)
    assert result.crs.to_epsg() == 4326


def test_load_osm_points_coordinates(osm_csv):
    result = load_osm_points(osm_csv)

    assert result.geometry.iloc[0].x == pytest.approx(13.40)
    assert result.geometry.iloc[0].y == pytest.approx(52.52)


def test_load_osm_points_missing_coordinates(osm_csv):
    result = load_osm_points(osm_csv)

    assert len(result) == 2
    assert result["name"].tolist() == ["Museum A", "Cafe B"]


def test_load_osm_points_preserves_postcode(osm_csv):
    result = load_osm_points(osm_csv)

    assert result["addr:postcode"].iloc[0] == "01234"

@pytest.fixture
def areas_csv(tmp_path, monkeypatch):
    """Create a small temporary geographical dataset."""
    datasets = tmp_path / "datasets"
    datasets.mkdir()

    file = datasets / "areas_test.csv"

    file.write_text(
        "PLZ;Bezirk;geometry\n"
        "12043;Neukoelln;POLYGON ((0 0, 1 0, 1 1, 0 1, 0 0))\n"
        "12043;Neukoelln;POLYGON ((1 0, 2 0, 2 1, 1 1, 1 0))\n"
        "10999;Kreuzberg;POLYGON ((0 1, 1 1, 1 2, 0 2, 0 1))\n",
        encoding="utf-8"
    )

    monkeypatch.chdir(tmp_path)

    return file.name


def test_load_areas_returns_geodataframe(areas_csv):
    result = load_areas(areas_csv, "PLZ")

    assert isinstance(result, gpd.GeoDataFrame)
    assert result.crs.to_epsg() == 4326


def test_load_areas_dissolves_polygons(areas_csv):
    result = load_areas(areas_csv, "PLZ")

    assert len(result) == 2

    area = result.loc[result["PLZ"] == 12043, "geometry"].iloc[0]

    assert area.geom_type == "Polygon"
    assert area.bounds == pytest.approx((0, 0, 2, 1))


def test_load_areas_returns_expected_columns(areas_csv):
    result = load_areas(areas_csv, "PLZ")

    assert result.columns.tolist() == ["PLZ", "geometry"]


def test_load_areas_supports_districts(areas_csv):
    result = load_areas(areas_csv, "Bezirk")

    assert len(result) == 2
    assert set(result["Bezirk"]) == {"Neukoelln", "Kreuzberg"}

