"""
This file will test the DayPlan class using pytest.
"""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
)
from berlin_day_planner.map_exploration.domain.indicator import Indicator
from berlin_day_planner.map_exploration.domain.map_selection import MapSelection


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


COLUMNS = ["stop", "name", "kind", "lat", "lon", "distance_from_previous_m"]


@pytest.fixture
def day_plan(bar_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi])


@pytest.fixture
def day_plan_2_stops(bar_poi: POI, cafe_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi, cafe_poi])


@pytest.fixture
def day_plan_duplicate_stops(bar_poi: POI, cafe_poi: POI) -> DayPlan:
    return DayPlan(stops=[bar_poi, cafe_poi, bar_poi])


# Todo: I stole the fixture from map_exploration conftest,
# so refactoring into a shared conftest might make sense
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


def get_nearest_neighbors(points: gpd.GeoDataFrame) -> None:
    places = points.copy()
    places["lat"] = places.geometry.y
    places["lon"] = places.geometry.x

    selection = ExplorationResult(
        selection=MapSelection("test", "PLZ"),
        pois=places,
        indicator=Indicator("PLZ", pd.DataFrame({"PLZ": [10999], "count": [3]})),
        details=pd.DataFrame(),
    )
    origin = POI("node", "1", "Bar A", "bar", 52.50, 13.42)

    neighbors = DayPlan(n_neighbors=3).get_nearest_neighbors(origin, selection)

    assert [neighbor.place_id for neighbor in neighbors] == [
        "node:2",  # ~132 m: 111 m north + 71 m east
        "way:3",  # ~661 m: 556 m south + 357 m west
        "node:4",  # ~69 km: 55.6 km north + 41.2 km east
    ]
    non_existing_origin = POI("42", "1", "42 A", "42", 42.42, 42.42)
    with pytest.raises(ValueError):
        DayPlan(n_neighbors=3).get_nearest_neighbors(non_existing_origin, selection)
    with pytest.raises(ValueError):
        DayPlan(n_neighbors=-42).get_nearest_neighbors(origin, selection)
    with pytest.raises(TypeError):
        DayPlan(n_neighbors=33.2).get_nearest_neighbors(origin, selection)  # type:ignore

    # Test the reduced amount of neighbors if selection is fewer than n_neighbors
    fewer_neighbors = DayPlan(n_neighbors=10).get_nearest_neighbors(origin, selection)
    assert fewer_neighbors == len(selection.pois)


def test_validate_n_neighbors() -> None:
    with pytest.raises(ValueError):
        DayPlan(stops=[], n_neighbors=-1)
    with pytest.raises(TypeError):
        DayPlan(stops=[], n_neighbors="hello")  # type:ignore
    assert DayPlan(stops=[], n_neighbors=3).n_neighbors == 3


def test_distance_between_pois_returns_approximate_meters() -> None:
    south = POI("node", "1", "South", "test", lat=52.500, lon=13.400)
    north = POI("node", "2", "North", "test", lat=52.501, lon=13.400)

    distance = DayPlan().distance_between_pois(south, north)

    assert distance == pytest.approx(111.2, abs=1.0)
    with pytest.raises(TypeError):
        DayPlan().distance_between_pois(south, "Not a POI")  # type:ignore


def test_day_plan_table_with_stops(cafe_poi: POI, bar_poi: POI) -> None:
    # Duplicates are allowed, so the cafe appears twice: cafe -> bar -> cafe
    plan = DayPlan(stops=[cafe_poi, bar_poi, cafe_poi])

    table = plan.day_plan_table()

    assert list(table.columns) == COLUMNS
    assert table["stop"].tolist() == [1, 2, 3]
    assert table["name"].tolist() == [cafe_poi.name, bar_poi.name, cafe_poi.name]
    assert table["kind"].tolist() == ["cafe", "kinddd", "cafe"]

    distances = table["distance_from_previous_m"]
    assert pd.isna(distances.iloc[0])  # first stop has no predecessor
    assert (distances.iloc[1:] > 0).all()
    # cafe -> bar and bar -> cafe are the same leg, so the values must match
    assert distances.iloc[1] == distances.iloc[2]


# def test_add_route(route):
#     pass

# TODO: Test the streamlit components
