
import geopandas as gpd
import pandas as pd
import pytest

from shapely.geometry import Point, box

from berlin_day_planner.data_preparation.infrastructure import (
    osm_downloader,
)

from berlin_day_planner.data_preparation.infrastructure.osm_downloader import (
    download_source,
    fetch_osm_features,
    transform_osm_features,
    save_osm_features,
)

from config import pdict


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
def general_source_config():
    """Configure a source without LGBTQ+ search criteria."""
    return {
        "tags": {
            "amenity": ["cafe", "bar"],
            "tourism": "museum",
            "shop": "books",
        },
        "file": "osm_general_test.csv",
        "subcat": "kind",
    }


@pytest.fixture
def osm_features_with_lgbtq_tags(osm_features):
    """Simulate OSM features with additional LGBTQ+ metadata."""
    features = osm_features.copy()

    features["gay"] = [
        "yes", None, "no", None, "yes"
    ]

    features["lgbtq:gay"] = [
        "yes", "yes", "no", None, "yes"
    ]

    features["lgbtq:lesbian"] = [
        "welcome", None, "no", None, "welcome"
    ]

    features["lgbtq:custom"] = [
        "yes", None, None, None, "yes"
    ]

    features["unrelated_tag"] = "irrelevant"

    return features


@pytest.fixture
def download_options(tmp_path):
    """Provide an isolated directory and explicit CRS configuration."""
    data_dir = tmp_path / "custom_data"
    data_dir.mkdir()

    return {
        "data_dir": data_dir,
        "crs_metric": "EPSG:25833",
        "crs_geo": "EPSG:4326",
    }


@pytest.fixture
def download_config(monkeypatch, osm_features):
    """Replace the external OSM request with controlled test data."""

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


def test_download_source_creates_csv(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    path = download_options["data_dir"] / "osm_test.csv"

    assert path.exists()


def test_download_source_filters_lgbtq_objects(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

    assert set(df["name"]) == {"Cafe A", "Museum B"}


def test_download_source_removes_duplicates(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

    assert len(df) == 2
    assert not df.duplicated(
        subset=["osm_type", "osm_id"]
    ).any()


def test_download_source_preserves_osm_identity(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

    identities = set(zip(df["osm_type"], df["osm_id"]))

    assert identities == {("node", 100), ("way", 100)}


def test_download_source_derives_kind(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

    kinds = df.set_index("name")["kind"]

    assert kinds["Cafe A"] == "cafe"
    assert kinds["Museum B"] == "museum"


def test_download_source_generates_coordinates(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

    points = df.set_index("name")

    assert points.loc["Cafe A", "lat"] == pytest.approx(52.50)
    assert points.loc["Cafe A", "lon"] == pytest.approx(13.42)

    assert points.loc["Museum B", "lat"] == pytest.approx(
        52.49, abs=0.0001
    )
    assert points.loc["Museum B", "lon"] == pytest.approx(
        13.44, abs=0.0001
    )


def test_download_source_adds_missing_columns(
    download_config, download_options
):
    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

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


def test_download_source_without_lgbtq_filter(
    download_config, download_options
):
    download_config["drop_no"] = False

    download_source(
        "Test source",
        download_config,
        **download_options,
    )

    df = pd.read_csv(
        download_options["data_dir"] / "osm_test.csv",
        sep=";",
    )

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

    result = transform_osm_features(
        osm_features,
        cfg,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert set(result["name"]) == {"Cafe A", "Museum B"}
    assert "geometry" not in result.columns


def test_save_osm_features_independently(tmp_path):
    """Verify CSV export without downloading or transforming data."""

    data_dir = tmp_path / "custom_data"
    data_dir.mkdir()

    df = pd.DataFrame({
        "osm_id": [100, 200],
        "name": ["Cafe A", "Museum B"],
    })

    cfg = {"file": "osm_test.csv"}

    save_osm_features(
        df,
        cfg,
        data_dir=data_dir,
    )

    result = pd.read_csv(
        data_dir / "osm_test.csv",
        sep=";",
    )

    pd.testing.assert_frame_equal(result, df)


def test_transform_osm_features_uses_configured_geo_crs(
    osm_features
):
    cfg = {
        "tags": {"lgbtq": True},
        "subcat": "kind",
        "drop_no": True,
    }

    result = transform_osm_features(
        osm_features,
        cfg,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:3857",
    )

    expected = gpd.GeoSeries(
        [Point(13.42, 52.50)],
        crs="EPSG:4326",
    ).to_crs("EPSG:3857").iloc[0]

    cafe = result.set_index("name").loc["Cafe A"]

    assert cafe["lon"] == pytest.approx(expected.x)
    assert cafe["lat"] == pytest.approx(expected.y)


def test_transform_osm_features_uses_configured_metric_crs(
    osm_features
):
    cfg = {
        "tags": {"lgbtq": True},
        "subcat": "kind",
        "drop_no": True,
    }

    result = transform_osm_features(
        osm_features,
        cfg,
        crs_metric="EPSG:3857",
        crs_geo="EPSG:4326",
    )

    expected = (
        gpd.GeoSeries(
            [box(13.43, 52.48, 13.45, 52.50)],
            crs="EPSG:4326",
        )
        .to_crs("EPSG:3857")
        .centroid
        .to_crs("EPSG:4326")
        .iloc[0]
    )

    museum = result.set_index("name").loc["Museum B"]

    assert museum["lon"] == pytest.approx(
        expected.x, abs=1e-8, rel=0
    )
    assert museum["lat"] == pytest.approx(
        expected.y, abs=1e-8, rel=0
    )


def test_transform_preserves_base_lgbtq_tags(
    osm_features_with_lgbtq_tags, general_source_config
):
    result = transform_osm_features(
        osm_features_with_lgbtq_tags,
        general_source_config,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    )

    assert "lgbtq" in result.columns
    assert "gay" in result.columns


def test_transform_preserves_all_lgbtq_subtags(
    osm_features_with_lgbtq_tags, general_source_config
):
    result = transform_osm_features(
        osm_features_with_lgbtq_tags,
        general_source_config,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    )

    expected_tags = {
        "lgbtq:gay",
        "lgbtq:lesbian",
        "lgbtq:custom",
    }

    assert expected_tags.issubset(result.columns)


def test_transform_preserves_lgbtq_tag_values(
    osm_features_with_lgbtq_tags, general_source_config
):
    result = transform_osm_features(
        osm_features_with_lgbtq_tags,
        general_source_config,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    ).set_index("name")

    assert result.loc["Cafe A", "lgbtq"] == "welcome"
    assert result.loc["Cafe A", "gay"] == "yes"
    assert result.loc["Cafe A", "lgbtq:lesbian"] == "welcome"

    assert result.loc["Bar C", "lgbtq"] == "no"
    assert result.loc["Bar C", "gay"] == "no"

    assert pd.isna(result.loc["Shop D", "lgbtq"])
    assert pd.isna(result.loc["Shop D", "gay"])


def test_transform_preserves_general_source_objects(
    osm_features_with_lgbtq_tags, general_source_config
):
    result = transform_osm_features(
        osm_features_with_lgbtq_tags,
        general_source_config,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    )

    assert len(result) == 4

    assert set(result["name"]) == {
        "Cafe A",
        "Museum B",
        "Bar C",
        "Shop D",
    }

    assert "unrelated_tag" not in result.columns


def test_download_source_saves_lgbtq_tags_for_general_source(
    monkeypatch,
    osm_features_with_lgbtq_tags,
    general_source_config,
    download_options,
):
    def fake_fetch(place, tags):
        assert tags == general_source_config["tags"]
        return osm_features_with_lgbtq_tags.copy()

    monkeypatch.setattr(
        osm_downloader.ox,
        "features_from_place",
        fake_fetch,
    )

    download_source(
        "General test source",
        general_source_config,
        **download_options,
    )

    result = pd.read_csv(
        download_options["data_dir"] / general_source_config["file"],
        sep=";",
    ).set_index("name")

    expected_tags = {
        "lgbtq",
        "gay",
        "lgbtq:gay",
        "lgbtq:lesbian",
        "lgbtq:custom",
    }

    assert expected_tags.issubset(result.columns)
    assert result.loc["Cafe A", "lgbtq"] == "welcome"
    assert result.loc["Bar C", "gay"] == "no"
    assert pd.isna(result.loc["Shop D", "lgbtq"])


def test_bars_and_nightlife_source_configuration():
    cfg = pdict["sources"]["Bars & nightlife"]

    assert cfg["tags"] == {
        "amenity": ["bar", "pub", "nightclub"]
    }

    assert cfg["file"] == "osm_bars.csv"
    assert cfg["subcat"] == "kind"
    assert cfg.get("show", True)
    assert not cfg.get("drop_no", False)


def test_transform_bars_and_nightlife_source():
    index = pd.MultiIndex.from_tuples(
        [
            ("node", 100),
            ("node", 200),
            ("way", 300),
        ],
        names=["element", "id"],
    )

    features = gpd.GeoDataFrame(
        {
            "name": ["Bar A", "Pub B", "Nightclub C"],
            "amenity": ["bar", "pub", "nightclub"],
            "lgbtq": ["welcome", None, "no"],
        },
        geometry=[
            Point(13.42, 52.50),
            Point(13.44, 52.48),
            Point(13.45, 52.49),
        ],
        index=index,
        crs="EPSG:4326",
    )

    cfg = pdict["sources"]["Bars & nightlife"]

    result = transform_osm_features(
        features,
        cfg,
        crs_metric="EPSG:25833",
        crs_geo="EPSG:4326",
    ).set_index("name")

    assert len(result) == 3

    assert result.loc["Bar A", "kind"] == "bar"
    assert result.loc["Pub B", "kind"] == "pub"
    assert result.loc["Nightclub C", "kind"] == "nightclub"

    assert result.loc["Bar A", "lgbtq"] == "welcome"
    assert pd.isna(result.loc["Pub B", "lgbtq"])
    assert result.loc["Nightclub C", "lgbtq"] == "no"
