import geopandas as gpd
import pytest
from shapely import Point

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
