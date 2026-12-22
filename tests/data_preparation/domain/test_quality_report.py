import pandas as pd
import pytest

from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)


@pytest.fixture
def report_inputs():
    """Provide plain data for domain quality checks."""
    return {
        "points": pd.DataFrame({
            "name": [
                "Cafe A", "Cafe A", "Museum B", None
            ],
            "cuisine": [
                "coffee", None, None, None
            ],
            "lat": [
                52.48, 52.48, 52.48, 53.0
            ],
            "lon": [
                13.44, 13.44001, 13.44002, 14.0
            ],
            "PLZ": [
                12043, 12043, 10999, None
            ],
            "addr:postcode": [
                "12043", "10115", "10999", None
            ],
        }),
        "areas": pd.DataFrame({
            "PLZ": [12043, 10999, 10115]
        }),
        "nearby_pairs": pd.DataFrame({
            "name_left": ["Cafe A", "Cafe A"],
            "name_right": ["Cafe A", "Museum B"],
        }),
        "subcat": "cuisine",
        "dup_distance_m": 10,
        "berlin_lat": (52.3, 52.7),
        "berlin_lon": (13.0, 13.8),
    }


def test_object_completeness(report_inputs):
    report = QualityReport.generate(**report_inputs)

    assert report.n_objects == 4
    assert report.n_without_name == 1
    assert report.subcategory == "cuisine"
    assert report.n_without_subcategory == 3


def test_near_duplicates_require_same_name(report_inputs):
    report = QualityReport.generate(**report_inputs)

    assert report.n_near_duplicates == 1


def test_postcode_and_area_consistency(report_inputs):
    report = QualityReport.generate(**report_inputs)

    assert report.n_with_postcode == 3
    assert report.n_comparable_postcodes == 3
    assert report.n_matching_postcodes == 2

    assert report.n_outside_plz == 1
    assert report.n_plz_areas == 3
    assert report.n_empty_plz_areas == 1


def test_geographical_bounds_are_inclusive(report_inputs):
    points = report_inputs["points"]

    points.loc[0, "lat"] = 52.3
    points.loc[1, "lon"] = 13.8

    report = QualityReport.generate(**report_inputs)

    assert report.n_implausible_coordinates == 1


def test_empty_dataset(report_inputs):
    report_inputs["points"] = (
        report_inputs["points"].iloc[0:0]
    )
    report_inputs["nearby_pairs"] = (
        report_inputs["nearby_pairs"].iloc[0:0]
    )

    report = QualityReport.generate(**report_inputs)

    assert report.n_objects == 0
    assert report.n_near_duplicates == 0
    assert report.n_empty_plz_areas == 3


def test_missing_subcategory_column(report_inputs):
    report_inputs["subcat"] = "unknown_category"

    report = QualityReport.generate(**report_inputs)

    assert report.subcategory is None
    assert report.n_without_subcategory is None
