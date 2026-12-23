import geopandas as gpd
import pandas as pd
import pytest

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.application.get_nearest_neighbors import (
    get_nearest_neighbors,
)
from berlin_day_planner.day_planning.application.search_places import search_places
from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
)
from berlin_day_planner.map_exploration.domain.indicator import Indicator
from berlin_day_planner.map_exploration.domain.map_selection import MapSelection


@pytest.fixture
def explo_result(points: gpd.GeoDataFrame) -> ExplorationResult:
    places = points.copy()
    places["lat"] = places.geometry.y
    places["lon"] = places.geometry.x
    places["place_id"] = (
        places["osm_type"].astype(str) + ":" + places["osm_id"].astype(str)
    )

    return ExplorationResult(
        selection=MapSelection("test", "PLZ"),
        pois=places,
        indicator=Indicator("PLZ", pd.DataFrame({"PLZ": [10999], "count": [3]})),
        details=pd.DataFrame(),
    )


@pytest.fixture
def origin_poi() -> POI:
    return POI("node", "1", "Bar A", "bar", 52.50, 13.42)


def test_validate_n_neighbors(origin_poi: POI, explo_result: ExplorationResult) -> None:
    with pytest.raises(ValueError):
        get_nearest_neighbors(origin_poi, explo_result, -1)

    with pytest.raises(TypeError):
        get_nearest_neighbors(origin_poi, explo_result, "hello")  # type: ignore[arg-type]

    assert len(get_nearest_neighbors(origin_poi, explo_result, 2)) == 2


def test_get_nearest_neighbors_returns_closest_first(
    origin_poi: POI, explo_result: ExplorationResult
) -> None:
    neighbors = get_nearest_neighbors(origin_poi, explo_result, 3)

    assert [neighbor.place_id for neighbor in neighbors] == [
        "node:2",
        "way:3",
        "node:4",
    ]


def test_get_nearest_neighbors_normalizes_missing_name_and_kind(
    origin_poi: POI, explo_result: ExplorationResult
) -> None:
    explo_result.pois.loc[
        explo_result.pois["place_id"] == "node:2", ["name", "kind"]
    ] = None

    neighbors = get_nearest_neighbors(origin_poi, explo_result, 3)
    neighbor = next(poi for poi in neighbors if poi.place_id == "node:2")

    assert neighbor.name == "Unnamed place"
    assert neighbor.kind == ""


def test_get_nearest_neighbors_rejects_unknown_origin(
    explo_result: ExplorationResult,
) -> None:
    unknown_origin = POI("node", "unknown", "Unknown", "bar", 52.50, 13.42)

    with pytest.raises(ValueError):
        get_nearest_neighbors(unknown_origin, explo_result, 3)


def test_get_nearest_neighbors_caps_at_available_candidates(
    origin_poi: POI, explo_result: ExplorationResult
) -> None:
    neighbors = get_nearest_neighbors(origin_poi, explo_result, 10)

    assert len(neighbors) == len(explo_result.pois) - 1


def test_search_places_filters_deduplicates_and_sorts() -> None:
    places = pd.DataFrame(
        {
            "place_id": ["1", "2", "2", "3"],
            "name": ["Zoo", "Museum Alpha", "Museum Alpha", "Cafe"],
            "kind": ["zoo", "museum", "museum", "cafe"],
        }
    )

    matches, total = search_places(places, "museum")

    assert total == 1
    assert matches["place_id"].tolist() == ["2"]


def test_search_places_searches_names_and_kinds_case_insensitively() -> None:
    places = pd.DataFrame(
        {
            "place_id": ["1", "2", "3"],
            "name": ["Alex Museum", "Cafe Berlin", None],
            "kind": ["gallery", "CAFE", "museum"],
        }
    )

    matches, total = search_places(places, "museum")

    assert total == 2
    assert set(matches["place_id"]) == {"1", "3"}


def test_search_places_caps_results_and_reports_unbounded_total() -> None:
    places = pd.DataFrame(
        {
            "place_id": ["1", "2", "3"],
            "name": ["Museum C", "Museum A", "Museum B"],
            "kind": ["museum", "museum", "museum"],
        }
    )

    matches, total = search_places(places, "museum", max_results=2)

    assert total == 3
    assert matches["name"].tolist() == ["Museum A", "Museum B"]
