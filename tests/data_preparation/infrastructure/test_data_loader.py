
import geopandas as gpd
import pytest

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
