from dataclasses import is_dataclass

import geopandas as gpd
import pandas as pd
import pytest

from core.methods import prepare_source

from berlin_day_planner.data_preparation.domain.poi import POI

from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)

from berlin_day_planner.data_preparation.infrastructure.data_preparator import (
    DataPreparator,
)

from berlin_day_planner.data_preparation.infrastructure.prepared_source import (
    PreparedSource,
)


@pytest.fixture
def source_config(tmp_path):
    """Create local datasets and configuration for data preparation."""
    datasets = tmp_path / "custom_data"
    datasets.mkdir()

    (datasets / "osm_test.csv").write_text(
    "osm_type;osm_id;name;lat;lon;addr:postcode;kind\n"
    "node;12345;Museum A;52.50;13.42;10999;museum\n"
    "way;12345;Cafe B;52.48;13.44;12043;cafe\n"
    "node;67890;Outside;53.00;14.00;;museum\n",
    encoding="utf-8"
    )

    (datasets / "plz_test.csv").write_text(
        "PLZ;geometry\n"
        "10999;POLYGON ((13.41 52.49, 13.43 52.49, "
        "13.43 52.51, 13.41 52.51, 13.41 52.49))\n"
        "12043;POLYGON ((13.43 52.47, 13.45 52.47, "
        "13.45 52.49, 13.43 52.49, 13.43 52.47))\n",
        encoding="utf-8"
    )

    (datasets / "districts_test.csv").write_text(
        "Bezirk;geometry\n"
        "Kreuzberg;POLYGON ((13.41 52.49, 13.43 52.49, "
        "13.43 52.51, 13.41 52.51, 13.41 52.49))\n"
        "Neukoelln;POLYGON ((13.43 52.47, 13.45 52.47, "
        "13.45 52.49, 13.43 52.49, 13.43 52.47))\n",
        encoding="utf-8"
    )

    return {
        "data_dir": datasets,
        "crs_geo": "EPSG:4326",
        "crs_metric": "EPSG:25833",
        "dup_distance_m": 10,
        "berlin_lat": (52.3, 52.7),
        "berlin_lon": (13.0, 13.8),
        "file_plz": "plz_test.csv",
        "file_dis": "districts_test.csv",
        "sources": {
            "Test source": {
                "file": "osm_test.csv",
                "subcat": "kind"
            }
        }
    }


@pytest.fixture
def prepared_source(source_config):
    """Prepare the test source using DataPreparator."""
    preparator = DataPreparator(source_config)

    return preparator.prepare_source("Test source")



def test_prepare_source_returns_expected_types(prepared_source):
    assert isinstance(prepared_source.points, gpd.GeoDataFrame)
    assert isinstance(prepared_source.plz, gpd.GeoDataFrame)
    assert isinstance(prepared_source.districts, gpd.GeoDataFrame)
    assert isinstance(prepared_source.quality, QualityReport)


def test_prepare_source_assigns_geographical_areas(prepared_source):
    points = prepared_source.points

    assert points.loc[0, "PLZ"] == 10999
    assert points.loc[0, "Bezirk"] == "Kreuzberg"

    assert points.loc[1, "PLZ"] == 12043
    assert points.loc[1, "Bezirk"] == "Neukoelln"


def test_prepare_source_preserves_unmatched_points(prepared_source):
    points = prepared_source.points

    assert len(points) == 3
    assert pd.isna(points.loc[2, "PLZ"])
    assert pd.isna(points.loc[2, "Bezirk"])


def test_prepare_source_returns_areas(prepared_source):
    plz = prepared_source.plz
    districts = prepared_source.districts

    assert set(plz["PLZ"]) == {10999, 12043}
    assert set(districts["Bezirk"]) == {"Kreuzberg", "Neukoelln"}


def test_prepare_source_generates_quality_report(prepared_source):
    quality = prepared_source.quality

    results = quality.to_dataframe().set_index("Check")["Result"]

    assert results["Number of objects"] == "3"
    assert results["Points outside all PLZ areas"] == "1"
    assert results["Implausible coordinates"] == "1"
    assert results["Objects without kind"] == "0 of 3 (0.0 %)"


def test_load_points_returns_geodataframe(source_config):
    preparator = DataPreparator(source_config)

    points = preparator.load_points("Test source")

    assert isinstance(points, gpd.GeoDataFrame)
    assert len(points) == 3
    assert points.crs.to_epsg() == 4326


def test_load_points_unknown_source(source_config):
    preparator = DataPreparator(source_config)

    with pytest.raises(KeyError):
        preparator.load_points("Unknown source")


def test_prepare_source_streamlit_compatibility(source_config):
    prepare_source.clear()

    try:
        points, plz, districts, quality = prepare_source(
            "Test source", source_config
        )

        assert len(points) == 3
        assert len(plz) == 2
        assert len(districts) == 2
        assert isinstance(quality, pd.DataFrame)
    finally:
        prepare_source.clear()


def test_load_pois_returns_list(source_config):
    preparator = DataPreparator(source_config)

    pois = preparator.load_pois("Test source")

    assert isinstance(pois, list)
    assert len(pois) == 3


def test_load_pois_returns_poi_objects(source_config):
    preparator = DataPreparator(source_config)

    pois = preparator.load_pois("Test source")

    assert all(isinstance(poi, POI) for poi in pois)


def test_load_pois_preserves_attributes(source_config):
    preparator = DataPreparator(source_config)

    poi = preparator.load_pois("Test source")[0]

    assert poi.osm_type == "node"
    assert poi.osm_id == "12345"
    assert poi.name == "Museum A"
    assert poi.kind == "museum"
    assert poi.lat == 52.50
    assert poi.lon == 13.42


def test_load_pois_preserves_unique_identity(source_config):
    preparator = DataPreparator(source_config)

    pois = preparator.load_pois("Test source")

    assert pois[0].place_id == "node:12345"
    assert pois[1].place_id == "way:12345"
    assert len({poi.place_id for poi in pois}) == 3


def test_load_pois_unknown_source(source_config):
    preparator = DataPreparator(source_config)

    with pytest.raises(KeyError):
        preparator.load_pois("Unknown source")

def test_load_pois_missing_name(source_config):
    preparator = DataPreparator(source_config)

    path = source_config["data_dir"] / "osm_test.csv"
    points = pd.read_csv(path, sep=";")
    points.loc[0, "name"] = None
    points.to_csv(path, sep=";", index=False)

    pois = preparator.load_pois("Test source")

    assert pois[0].name == "Unnamed place"


def test_load_pois_missing_kind(source_config):
    preparator = DataPreparator(source_config)

    path = source_config["data_dir"] / "osm_test.csv"
    points = pd.read_csv(path, sep=";")
    points.loc[0, "kind"] = None
    points.to_csv(path, sep=";", index=False)

    pois = preparator.load_pois("Test source")

    assert pois[0].kind == ""


def test_load_pois_empty_dataset(source_config):
    preparator = DataPreparator(source_config)

    path = source_config["data_dir"] / "osm_test.csv"
    points = pd.read_csv(path, sep=";")
    points.iloc[:0].to_csv(path, sep=";", index=False)

    assert preparator.load_pois("Test source") == []


def test_load_pois_missing_kind_column(source_config):
    preparator = DataPreparator(source_config)

    path = source_config["data_dir"] / "osm_test.csv"
    points = pd.read_csv(path, sep=";")
    points = points.drop(columns="kind")
    points.to_csv(path, sep=";", index=False)

    pois = preparator.load_pois("Test source")

    assert len(pois) == 3
    assert all(poi.kind == "" for poi in pois)


def test_prepare_source_returns_dataclass(prepared_source):
    assert is_dataclass(prepared_source)


def test_prepare_source_returns_prepared_source_instance(prepared_source):
    assert isinstance(prepared_source, PreparedSource)


def test_prepare_source_exposes_numerical_quality_metrics(prepared_source):
    quality = prepared_source.quality

    assert quality.n_objects == 3
    assert quality.n_outside_plz == 1
    assert quality.n_implausible_coordinates == 1
    assert quality.subcategory == "kind"
    assert quality.n_without_subcategory == 0
