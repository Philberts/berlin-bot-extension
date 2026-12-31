"""Shared test data for map exploration: two PLZ areas, one district, four POIs."""

import geopandas as gpd
import pytest
from shapely.geometry import Point, box


@pytest.fixture
def plz():
    """Two neighbouring PLZ squares. 10999 gets POIs, 12043 stays empty."""
    return gpd.GeoDataFrame(
        {"PLZ": [10999, 12043]},
        geometry=[box(13.41, 52.49, 13.43, 52.51), box(13.43, 52.47, 13.45, 52.49)],
        crs="EPSG:4326",
    )


@pytest.fixture
def districts():
    """One district covering both PLZ areas."""
    return gpd.GeoDataFrame(
        {"Bezirk": ["Friedrichshain-Kreuzberg"]},
        geometry=[box(13.41, 52.47, 13.45, 52.51)],
        crs="EPSG:4326",
    )


@pytest.fixture
def points():
    """POIs as delivered by data_preparation: PLZ and Bezirk already assigned.

    The last one lies outside all areas (PLZ and Bezirk missing).
    """
    return gpd.GeoDataFrame(
        {
            "osm_type": ["node", "node", "way", "node"],
            "osm_id": ["1", "2", "3", "4"],
            "name": ["Bar A", "Cafe <B>", None, "Far away"],
            "kind": ["bar", "cafe;bar", "museum", "bar"],
            "opening_hours": ["Mo-Fr 18:00-02:00", None, "Tu-Su 10:00-18:00", None],
            "wheelchair": ["yes", "no", None, None],
            "lgbtq": ["primary", "welcome", None, "primary"],
            "PLZ": [10999, 10999, 10999, None],
            "Bezirk": ["Friedrichshain-Kreuzberg"] * 3 + [None],
        },
        geometry=[
            Point(13.42, 52.50),
            Point(13.421, 52.501),
            Point(13.415, 52.495),
            Point(14.00, 53.00),
        ],
        crs="EPSG:4326",
    )
