"""
This file will test the DayPlan class using pytest.
"""

import pytest

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.domain.day_plan import DayPlan


@pytest.fixture
def bar_poi() -> POI:
    return POI(
        osm_type="bar",
        osm_id="abcdefg",
        name="CoolBar",
        kind="kinddd",
        lat=35.5,
        lon=40.2,
    )


@pytest.fixture
def cafe_poi() -> POI:
    return POI(
        osm_type="node",
        osm_id="123456789",
        name="Café Einstein Stammhaus",
        kind="cafe",
        lat=52.5014,
        lon=13.3427,
    )


@pytest.fixture
def park_poi():
    return POI(
        osm_type="way",
        osm_id="234567890",
        name="Tempelhofer Feld",
        kind="park",
        lat=52.4730,
        lon=13.4039,
    )


@pytest.fixture
def day_plan(bar_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi])


@pytest.fixture
def day_plan_2_stops(bar_poi: POI, cafe_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi, cafe_poi])


@pytest.fixture
def day_plan_duplicate_stops(bar_poi: POI, cafe_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi, cafe_poi, bar_poi])


def test_init_day_plan(day_plan: DayPlan, bar_poi: POI) -> None:
    """Test initialization of DayPlan with a POI"""
    assert day_plan.stops == [bar_poi]


def test_add(bar_poi: POI) -> None:
    day_plan = DayPlan()
    day_plan.add(bar_poi)
    # successfully add it
    assert bar_poi in day_plan.stops
    # reassure length of stops is now 1
    assert len(day_plan.stops) == 1
    # explicity fail adding of objects that are not POI
    with pytest.raises(TypeError):
        day_plan.add(["bar", "abd"])  # type:ignore


def test_remove(
    bar_poi: POI,
    park_poi: POI,
    day_plan_duplicate_stops: DayPlan,
) -> None:
    day_plan_duplicate_stops.remove(1)  # removes cafe_poi
    assert day_plan_duplicate_stops.stops == [bar_poi, bar_poi]
    day_plan_duplicate_stops.remove(0)
    assert day_plan_duplicate_stops.stops == [bar_poi]

    # Explicitly reject values that are not valid indexes
    with pytest.raises(TypeError):
        day_plan_duplicate_stops.remove("0")  # type:ignore
    with pytest.raises(TypeError):
        day_plan_duplicate_stops.remove(bar_poi)  # type:ignore

    # Test Valid Indices (non negative and not bigger than list)
    populated_plan = DayPlan(stops=[bar_poi, park_poi])
    with pytest.raises(IndexError):
        populated_plan.remove(-1)
    with pytest.raises(IndexError):
        populated_plan.remove(2)


def test_clear_plan(day_plan_2_stops: DayPlan) -> None:
    # Sanity Check
    assert len(day_plan_2_stops.stops) == 2
    day_plan_2_stops.clear_plan()
    assert day_plan_2_stops.stops == []


def test_reorder(day_plan_2_stops: DayPlan, bar_poi: POI, park_poi: POI) -> None:
    day_plan_2_stops.reorder(bar_poi, 1)
    # Check that indeed bar_poi switched from index 0 to 1
    assert day_plan_2_stops.stops[1] == bar_poi
    # Check that Parameters given are POI and int
    with pytest.raises(TypeError):
        day_plan_2_stops.reorder("Not a POI", 1)  # type:ignore
    with pytest.raises(TypeError):
        day_plan_2_stops.reorder(bar_poi, 1.5)  # type:ignore
    # Check valid value range of target position
    with pytest.raises(ValueError):
        day_plan_2_stops.reorder(bar_poi, -1)
    with pytest.raises(IndexError):
        day_plan_2_stops.reorder(bar_poi, 2)
    # Check that poi actually is in the DayPlan.stops
    with pytest.raises(ValueError):
        day_plan_2_stops.reorder(park_poi, 1)


def test_add_route(route):
    pass


def find_nearest_neighbors(origin, limit):
    pass
