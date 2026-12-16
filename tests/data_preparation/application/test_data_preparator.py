
import geopandas as gpd
import pandas as pd
import pytest

from core.methods import prepare_source


@pytest.fixture
def source_config(tmp_path, monkeypatch):
    """Create local datasets and configuration for data preparation."""
    datasets = tmp_path / "datasets"
    datasets.mkdir()

    (datasets / "osm_test.csv").write_text(
        "name;lat;lon;addr:postcode;kind\n"
        "Museum A;52.50;13.42;10999;museum\n"
        "Cafe B;52.48;13.44;12043;cafe\n"
        "Outside;53.00;14.00;;museum\n",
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

    monkeypatch.chdir(tmp_path)

    return {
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
    """Prepare the test source using the existing implementation."""
    return prepare_source("Test source", source_config)



def test_prepare_source_returns_expected_types(prepared_source):
    points, plz, districts, quality = prepared_source

    assert isinstance(points, gpd.GeoDataFrame)
    assert isinstance(plz, gpd.GeoDataFrame)
    assert isinstance(districts, gpd.GeoDataFrame)
    assert isinstance(quality, pd.DataFrame)


def test_prepare_source_assigns_geographical_areas(prepared_source):
    points, _, _, _ = prepared_source

    assert points.loc[0, "PLZ"] == 10999
    assert points.loc[0, "Bezirk"] == "Kreuzberg"

    assert points.loc[1, "PLZ"] == 12043
    assert points.loc[1, "Bezirk"] == "Neukoelln"


def test_prepare_source_preserves_unmatched_points(prepared_source):
    points, _, _, _ = prepared_source

    assert len(points) == 3
    assert pd.isna(points.loc[2, "PLZ"])
    assert pd.isna(points.loc[2, "Bezirk"])


def test_prepare_source_returns_areas(prepared_source):
    _, plz, districts, _ = prepared_source

    assert set(plz["PLZ"]) == {10999, 12043}
    assert set(districts["Bezirk"]) == {"Kreuzberg", "Neukoelln"}


def test_prepare_source_generates_quality_report(prepared_source):
    _, _, _, quality = prepared_source

    results = quality.set_index("Check")["Result"]

    assert results["Number of objects"] == "3"
    assert results["Points outside all PLZ areas"] == "1"
    assert results["Implausible coordinates"] == "1"
    assert results["Objects without kind"] == "0 of 3 (0.0 %)"
