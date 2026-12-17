
import geopandas as gpd
import pandas as pd
import pytest

from shapely.geometry import Point, box

from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)


@pytest.fixture
def points():
    """Create POIs with known data quality problems."""
    return gpd.GeoDataFrame(
        {
            "name": [
                "Cafe A", "Cafe A", "Museum B",
                None, "Cafe C", "Cafe A"
            ],
            "cuisine": [
                "coffee", "coffee", None,
                None, "coffee", "coffee"
            ],
            "PLZ": [
                12043, 12043, 10999,
                10999, None, 12043
            ],
            "addr:postcode": [
                "12043", "12043", "10115",
                None, None, "12043"
            ]
        },
        geometry=[
            Point(13.44, 52.48),
            Point(13.44001, 52.48),
            Point(13.42, 52.50),
            Point(13.43, 52.50),
            Point(14.00, 53.00),
            Point(13.45, 52.48)
        ],
        crs="EPSG:4326"
    )


@pytest.fixture
def areas():
    """Create three postal code areas."""
    return gpd.GeoDataFrame(
        {"PLZ": [12043, 10999, 10115]},
        geometry=[
            box(13.43, 52.47, 13.46, 52.49),
            box(13.41, 52.49, 13.44, 52.51),
            box(13.37, 52.52, 13.40, 52.54)
        ],
        crs="EPSG:4326"
    )


@pytest.fixture
def quality_config():
    """Provide explicit parameters for data quality checks."""
    return {
        "crs_metric": "EPSG:25833",
        "dup_distance_m": 10,
        "berlin_lat": (52.3, 52.7),
        "berlin_lon": (13.0, 13.8),
    }


@pytest.fixture
def report(points, areas, quality_config):
    """Generate a quality report for the test dataset."""
    return QualityReport.generate(
        points,
        areas,
        subcat="cuisine",
        **quality_config,
    ).to_dataframe()


def test_quality_report_structure(report):
    assert isinstance(report, pd.DataFrame)
    assert report.columns.tolist() == ["Check", "Result"]
    assert len(report) == 9


def test_quality_report_object_count(report):
    results = report.set_index("Check")["Result"]

    assert results["Number of objects"] == "6"


def test_quality_report_missing_values(report):
    results = report.set_index("Check")["Result"]

    assert results["Objects without name"] == "1 of 6 (16.7 %)"
    assert results["Objects without cuisine"] == "2 of 6 (33.3 %)"


def test_quality_report_near_duplicates(report):
    results = report.set_index("Check")["Result"]

    assert results[
        "Near-duplicates (pairs with same name, within 10 m)"
    ] == "1"


def test_quality_report_geographical_checks(report):
    results = report.set_index("Check")["Result"]

    assert results["Points outside all PLZ areas"] == "1"
    assert results["Implausible coordinates"] == "1"


def test_quality_report_postcode_consistency(report):
    results = report.set_index("Check")["Result"]

    assert results["Objects with addr:postcode"] == "4 of 6 (66.7 %)"
    assert results[
        "addr:postcode equals PLZ of spatial join"
    ] == "3 of 4 (75.0 %)"


def test_quality_report_empty_areas(report):
    results = report.set_index("Check")["Result"]

    assert results[
        "PLZ areas without any object"
    ] == "1 of 3 (33.3 %)"


def test_quality_report_without_subcategory(
    points, areas, quality_config
):
    result = QualityReport.generate(
        points, areas, **quality_config
    ).to_dataframe()

    assert len(result) == 8
    assert "Objects without cuisine" not in result["Check"].values


def test_quality_report_empty_dataset(
    points, areas, quality_config
):
    result = QualityReport.generate(
        points.iloc[0:0], areas, **quality_config
    ).to_dataframe()

    results = result.set_index("Check")["Result"]

    assert results["Number of objects"] == "0"
    assert results["Objects without name"] == "no data"
    assert results[
        "PLZ areas without any object"
    ] == "3 of 3 (100.0 %)"


def test_quality_report_generate_returns_instance(
    points, areas, quality_config
):
    result = QualityReport.generate(
        points, areas, **quality_config
    )

    assert isinstance(result, QualityReport)


def test_quality_report_uses_configured_duplicate_distance(
    points, areas, quality_config
):
    quality_config["dup_distance_m"] = 1000

    result = QualityReport.generate(
        points, areas, **quality_config
    ).to_dataframe()

    results = result.set_index("Check")["Result"]

    assert results[
        "Near-duplicates (pairs with same name, within 1000 m)"
    ] == "3"


def test_quality_report_uses_configured_geographical_bounds(
    points, areas, quality_config
):
    quality_config["berlin_lat"] = (52.0, 54.0)
    quality_config["berlin_lon"] = (13.0, 15.0)

    result = QualityReport.generate(
        points, areas, **quality_config
    ).to_dataframe()

    results = result.set_index("Check")["Result"]

    assert results["Implausible coordinates"] == "0"
