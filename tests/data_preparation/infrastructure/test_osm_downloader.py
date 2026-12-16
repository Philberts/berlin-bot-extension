
import geopandas as gpd
import pandas as pd
import pytest

from shapely.geometry import Point, box

from berlin_day_planner.data_preparation.infrastructure import (
    osm_downloader,
)
from berlin_day_planner.data_preparation.infrastructure.osm_downloader import (
    download_source,
)

from berlin_day_planner.data_preparation.infrastructure.osm_downloader import (
    download_source,
    fetch_osm_features,
    transform_osm_features,
    save_osm_features,
)


@pytest.fixture
def osm_features():
    """Simulate geographical features returned by OSMnx."""

    index = pd.MultiIndex.from_tuples(
        [
            ("node", 100),
            ("way", 100),
            ("node", 200),
            ("node", 300),
            ("node", 100),
        ],
        names=["element", "id"],
    )

    return gpd.GeoDataFrame(
        {
            "name": [
                "Cafe A",
                "Museum B",
                "Bar C",
                "Shop D",
                "Cafe A",
            ],
            "amenity": [
                "cafe",
                None,
                "bar",
                None,
                "cafe",
            ],
            "tourism": [
                None,
                "museum",
                None,
                None,
                None,
            ],
            "shop": [
                None,
                None,
                None,
                "books",
                None,
            ],
            "lgbtq": [
                "welcome",
                "yes",
                "no",
                None,
                "welcome",
            ],
        },
        geometry=[
            Point(13.42, 52.50),
            box(13.43, 52.48, 13.45, 52.50),
            Point(13.44, 52.48),
            Point(13.45, 52.49),
            Point(13.42, 52.50),
        ],
        index=index,
        crs="EPSG:4326",
    )


@pytest.fixture
def download_config(tmp_path, monkeypatch, osm_features):
    """Replace the external OSM request with controlled test data."""

    datasets = tmp_path / "datasets"
    datasets.mkdir()

    monkeypatch.chdir(tmp_path)

    def fake_features_from_place(place, tags):
        return osm_features.copy()

    monkeypatch.setattr(
        osm_downloader.ox,
        "features_from_place",
        fake_features_from_place,
    )

    return {
        "tags": {"lgbtq": True},
        "file": "osm_test.csv",
        "subcat": "kind",
        "drop_no": True,
    }


def test_download_source_creates_csv(download_config):
    download_source("Test source", download_config)

    from pathlib import Path

    assert Path("datasets/osm_test.csv").exists()


def test_download_source_filters_lgbtq_objects(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    assert set(df["name"]) == {"Cafe A", "Museum B"}


def test_download_source_removes_duplicates(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    assert len(df) == 2
    assert not df.duplicated(
        subset=["osm_type", "osm_id"]
    ).any()


def test_download_source_preserves_osm_identity(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    identities = set(zip(df["osm_type"], df["osm_id"]))

    assert identities == {("node", 100), ("way", 100)}


def test_download_source_derives_kind(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    kinds = df.set_index("name")["kind"]

    assert kinds["Cafe A"] == "cafe"
    assert kinds["Museum B"] == "museum"


def test_download_source_generates_coordinates(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")
    points = df.set_index("name")

    assert points.loc["Cafe A", "lat"] == pytest.approx(52.50)
    assert points.loc["Cafe A", "lon"] == pytest.approx(13.42)

    assert points.loc["Museum B", "lat"] == pytest.approx(
        52.49, abs=0.0001
    )
    assert points.loc["Museum B", "lon"] == pytest.approx(
        13.44, abs=0.0001
    )


def test_download_source_adds_missing_columns(download_config):
    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    expected_columns = {
        "osm_type",
        "osm_id",
        "name",
        "lat",
        "lon",
        "cuisine",
        "brand",
        "operator",
        "access",
        "opening_hours",
        "wheelchair",
        "addr:postcode",
        "kind",
        "lgbtq",
    }

    assert set(df.columns) == expected_columns
    assert df["opening_hours"].isna().all()


def test_download_source_without_lgbtq_filter(download_config):
    download_config["drop_no"] = False

    download_source("Test source", download_config)

    df = pd.read_csv("datasets/osm_test.csv", sep=";")

    assert len(df) == 4
    assert set(df["name"]) == {
        "Cafe A",
        "Museum B",
        "Bar C",
        "Shop D",
    }


def test_fetch_osm_features_passes_correct_arguments(monkeypatch, osm_features):
    """Verify that the correct location and tags are sent to OSMnx."""

    calls = []

    def fake_fetch(place, tags):
        calls.append((place, tags))
        return osm_features.copy()

    monkeypatch.setattr(
        osm_downloader.ox,
        "features_from_place",
        fake_fetch,
    )

    cfg = {"tags": {"lgbtq": True}}

    result = fetch_osm_features(cfg)

    assert calls == [("Berlin, Germany", cfg["tags"])]
    assert isinstance(result, gpd.GeoDataFrame)
    assert len(result) == 5


def test_transform_osm_features_independently(osm_features):
    """Verify data transformation without API calls or file operations."""

    cfg = {
        "tags": {"lgbtq": True},
        "subcat": "kind",
        "drop_no": True,
    }

    result = transform_osm_features(osm_features, cfg)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert set(result["name"]) == {"Cafe A", "Museum B"}
    assert "geometry" not in result.columns


def test_save_osm_features_independently(tmp_path, monkeypatch):
    """Verify CSV export without downloading or transforming data."""

    datasets = tmp_path / "datasets"
    datasets.mkdir()

    monkeypatch.chdir(tmp_path)

    df = pd.DataFrame({
        "osm_id": [100, 200],
        "name": ["Cafe A", "Museum B"],
    })

    cfg = {"file": "osm_test.csv"}

    save_osm_features(df, cfg)

    result = pd.read_csv(
        datasets / "osm_test.csv",
        sep=";",
    )

    pd.testing.assert_frame_equal(result, df)
