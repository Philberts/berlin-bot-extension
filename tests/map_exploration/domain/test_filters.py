import pandas as pd
import pytest

#from core.methods import filter_category, category_options
from berlin_day_planner.map_exploration.domain.filters import (
    filter_category,
    category_options,
)


@pytest.fixture
def sample_places():
    return pd.DataFrame({
        "name": ["Place A", "Place B", "Place C", "Place D"],
        "cuisine": ["italian", "italian; pizza", "pizza", None]
    })


def test_filter_single_category(sample_places):
    result = filter_category(sample_places, "cuisine", "italian")

    assert result["name"].tolist() == ["Place A", "Place B"]


def test_filter_multiple_categories(sample_places):
    result = filter_category(sample_places, "cuisine", "pizza")

    assert result["name"].tolist() == ["Place B", "Place C"]


def test_filter_all(sample_places):
    result = filter_category(sample_places, "cuisine", "All")

    pd.testing.assert_frame_equal(result, sample_places)


def test_filter_missing_column(sample_places):
    result = filter_category(sample_places, "unknown", "pizza")

    pd.testing.assert_frame_equal(result, sample_places)


def test_filter_no_matches(sample_places):
    result = filter_category(sample_places, "cuisine", "chinese")

    assert result.empty


def test_category_options(sample_places):
    result = category_options(sample_places, "cuisine")

    assert set(result) == {"italian", "pizza"}


def test_category_options_limit(sample_places):
    result = category_options(sample_places, "cuisine", n=1)

    assert len(result) == 1
    assert result[0] in {"italian", "pizza"}


def test_category_options_missing_column(sample_places):
    result = category_options(sample_places, "unknown")

    assert result == []