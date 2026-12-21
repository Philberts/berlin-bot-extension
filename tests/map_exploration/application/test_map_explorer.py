import pytest

from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)


@pytest.fixture
def explorer(points, plz, districts):
    return MapExplorer(points, plz, districts, category_column="kind")


def test_explore_without_filter(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))

    assert len(result.pois) == 4


def test_explore_filters_category(explorer):
    result = explorer.explore(
        MapSelection("LGBTQ+ places", "PLZ", category="cafe")
    )

    assert result.pois["name"].tolist() == ["Cafe <B>"]
    assert result.indicator.table["count"].sum() == 1


def test_explore_uses_selected_area_unit(explorer):
    result = explorer.explore(MapSelection("LGBTQ+ places", "Bezirk"))

    assert result.indicator.table["Bezirk"].tolist() == [
        "Friedrichshain-Kreuzberg"
    ]


def test_explore_returns_details_for_filtered_pois(explorer):
    result = explorer.explore(
        MapSelection("LGBTQ+ places", "PLZ", category="museum")
    )

    assert result.details["name"].tolist() == ["Unnamed place"]


def test_explore_keeps_selection(explorer):
    selection = MapSelection("LGBTQ+ places", "PLZ", category="bar")

    result = explorer.explore(selection)

    assert result.selection is selection


def test_category_options(explorer):
    assert set(explorer.category_options()) == {"bar", "cafe", "museum"}


def test_explore_with_category_without_matches(explorer):
    result = explorer.explore(
        MapSelection("LGBTQ+ places", "PLZ", category="sauna")
    )

    assert result.pois.empty
    assert result.indicator.table["count"].tolist() == [0, 0]