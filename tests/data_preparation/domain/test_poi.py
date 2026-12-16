
import pytest

from berlin_day_planner.data_preparation.domain.poi import POI


@pytest.fixture
def poi():
    """Create a sample point of interest."""
    return POI(
        osm_type="node",
        osm_id="12345",
        name="Berlin Cafe",
        kind="cafe",
        lat=52.48,
        lon=13.44
    )


def test_poi_attributes(poi):
    assert poi.osm_type == "node"
    assert poi.osm_id == "12345"
    assert poi.name == "Berlin Cafe"
    assert poi.kind == "cafe"
    assert poi.lat == 52.48
    assert poi.lon == 13.44


def test_poi_place_id(poi):
    assert poi.place_id == "node:12345"


def test_poi_different_osm_types(poi):
    other = POI(
        osm_type="way",
        osm_id="12345",
        name="Berlin Cafe",
        kind="cafe",
        lat=52.48,
        lon=13.44
    )

    assert poi.place_id != other.place_id


def test_poi_identity_preserved_after_name_change(poi):
    original_id = poi.place_id

    poi.name = "Berlin Coffee"

    assert poi.place_id == original_id
