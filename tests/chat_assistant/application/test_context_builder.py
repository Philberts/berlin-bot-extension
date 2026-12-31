
import geopandas as gpd
import pandas as pd
import pytest

from berlin_day_planner.chat_assistant.application.context_builder import (
    ContextBuilder,
)
from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.infrastructure.fake_poi_repository import (
    FakePoiRepository,
)
from berlin_day_planner.data_preparation.domain.quality_report import (
    QualityReport,
)


@pytest.fixture
def exploration_result():
    pois = pd.DataFrame(
        {
            "name": ["Cafe Alpha", "Bar Beta", "Cafe Gamma"],
            "amenity": ["cafe", "bar", "cafe"],
            "PLZ": ["10115", "10117", "10115"],
            "opening_hours": ["Mo-Fr 09:00-18:00", None, None],
            "wheelchair": ["yes", "no", None],
            "lgbtq": ["yes", None, None],
            "lgbtq:gay": ["yes", None, None],
        }
    )

    areas = pd.DataFrame(
        {"PLZ": ["10115", "10117", "10119"]}
    )

    repository = FakePoiRepository(
        pois={"Test source": pois},
        areas={"PLZ": areas},
    )

    explorer = MapExplorer(
        repository=repository,
        category_columns={"Test source": "amenity"},
    )

    selection = MapSelection(
        source_label="Test source",
        area_key="PLZ",
        category="All",
    )

    return explorer.explore(selection)


@pytest.fixture
def quality_report():
    return QualityReport(
        n_objects=3,
        n_without_name=0,
        subcategory="amenity",
        n_without_subcategory=0,
        n_near_duplicates=0,
        dup_distance_m=10,
        n_outside_plz=0,
        n_implausible_coordinates=0,
        n_with_postcode=3,
        n_comparable_postcodes=3,
        n_matching_postcodes=3,
        n_plz_areas=3,
        n_empty_plz_areas=1,
    )


def test_build_includes_exploration_summary(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "Test source" in context
    assert "PLZ" in context
    assert "Number of places: 3" in context


def test_build_includes_area_ranking(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "10115" in context
    assert "Areas without places: 1 of 3" in context


def test_build_includes_quality_report(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "Objects without name" in context
    assert "Near-duplicates" in context


def test_build_includes_place_names(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "Cafe Alpha" in context
    assert "Bar Beta" in context


def test_build_includes_lgbtq_group_tags(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "gay" in context


def test_build_does_not_include_coordinates(exploration_result, quality_report):
    context = ContextBuilder().build(exploration_result, quality_report)

    assert "13.4" not in context
    assert "52.5" not in context


def test_build_supports_optional_day_plan(exploration_result, quality_report):
    context = ContextBuilder().build(
        exploration_result,
        quality_report,
        day_plan="Visit Cafe Alpha first",
    )

    assert "DAY PLAN" in context
    assert "Visit Cafe Alpha first" in context
