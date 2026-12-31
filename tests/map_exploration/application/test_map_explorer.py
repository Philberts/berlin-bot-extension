import pytest

from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.application.ports import (
    SourceNotAvailableError,
    UnknownSourceError,
)
from berlin_day_planner.map_exploration.infrastructure.fake_poi_repository import (
    FakePoiRepository,
)

CATEGORY_COLUMNS = {"LGBTQ+ places": "kind", "Culture": "kind"}


@pytest.fixture
def explorer():
    return MapExplorer(FakePoiRepository(), CATEGORY_COLUMNS)



def test_explore_without_filter(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))

    assert result.has_pois
    assert len(result.pois) == 4


def test_explore_filters_category(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ", category="cafe"))

    assert result.pois["name"].tolist() == ["Cafe <B>"]
    assert result.indicator.table["count"].sum() == 1


def test_explore_uses_selected_area_unit(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "Bezirk"))

    assert result.indicator.table["Bezirk"].tolist() == ["Friedrichshain-Kreuzberg"]


def test_explore_keeps_areas_without_pois(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))
    counts = dict(zip(result.indicator.table["PLZ"], result.indicator.table["count"]))
    assert counts == {10999: 3, 12043: 0}


def test_explore_returns_details_for_filtered_pois(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ", category="museum"))

    assert result.details["name"].tolist() == ["Unnamed place"]


def test_explore_marks_lgbtq_positive_pois(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))

    assert result.pois["lgbtq_positive"].tolist() == [True, True, False, True]


def test_explore_returns_pois_without_geometry(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))

    assert "lat" in result.pois
    assert "lon" in result.pois
    assert "geometry" not in result.pois


def test_explore_keeps_selection(explorer):
    selection = MapSelection("LGBTQ+ places", "PLZ", category="bar")
    result = explorer.explore(selection)

    assert result.selection is selection


def test_category_options(explorer):
    assert set(explorer.category_options("LGBTQ+ places")) == {"bar", "cafe", "museum"}


def test_explore_with_category_without_matches(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ", category="sauna"))

    assert not result.has_pois
    assert result.indicator.table["count"].tolist() == [0, 0]


def test_explore_unknown_source_raises(explorer):
    with pytest.raises(UnknownSourceError):
        explorer.explore(MapSelection("SthThatDoesntExist", "PLZ"))


def test_explore_source_without_data_raises():
    explorer = MapExplorer(FakePoiRepository(unavailable={"Culture"}), CATEGORY_COLUMNS)

    with pytest.raises(SourceNotAvailableError):
        explorer.explore(MapSelection("Culture", "PLZ"))
