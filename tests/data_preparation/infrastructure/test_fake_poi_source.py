"""Tests for the in-memory POI source adapter."""

import pytest

from berlin_day_planner.data_preparation.application.ports import (
    PoiSource,
)
from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.data_preparation.infrastructure.fake_poi_source import (
    FakePoiSource,
)


@pytest.fixture
def museum():
    """Create a sample museum."""
    return POI(
        osm_type="node",
        osm_id="12345",
        name="Museum A",
        kind="museum",
        lat=52.50,
        lon=13.42,
    )


@pytest.fixture
def cafe():
    """Create a sample cafe."""
    return POI(
        osm_type="way",
        osm_id="12345",
        name="Cafe B",
        kind="cafe",
        lat=52.48,
        lon=13.44,
    )


@pytest.fixture
def fake_source(museum, cafe) -> PoiSource:
    """Provide an in-memory source with controlled POI data."""
    return FakePoiSource(
        {
            "Culture": [museum],
            "Cafes": [cafe],
            "All places": [museum, cafe],
            "Empty source": [],
        }
    )


def test_fake_source_returns_expected_pois(
    fake_source, museum, cafe
):
    result = fake_source.load_pois("All places")

    assert result == [museum, cafe]


def test_fake_source_selects_requested_source(
    fake_source, museum, cafe
):
    assert fake_source.load_pois("Culture") == [museum]
    assert fake_source.load_pois("Cafes") == [cafe]


def test_fake_source_returns_poi_objects(fake_source):
    result = fake_source.load_pois("All places")

    assert isinstance(result, list)
    assert len(result) == 2
    assert all(isinstance(poi, POI) for poi in result)


def test_fake_source_returns_empty_list(fake_source):
    assert fake_source.load_pois("Empty source") == []


def test_fake_source_rejects_unknown_source(fake_source):
    with pytest.raises(KeyError):
        fake_source.load_pois("Unknown source")


def test_fake_source_protects_internal_data(
    fake_source, museum, cafe
):
    result = fake_source.load_pois("All places")

    result.clear()

    assert fake_source.load_pois("All places") == [
        museum,
        cafe,
    ]


def test_fake_source_copies_input_data(museum, cafe):
    original = [museum, cafe]

    source = FakePoiSource({"Test source": original})

    original.clear()

    assert source.load_pois("Test source") == [
        museum,
        cafe,
    ]
