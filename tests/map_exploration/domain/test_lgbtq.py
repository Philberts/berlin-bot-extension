import pandas as pd

from berlin_day_planner.map_exploration.domain.lgbtq import is_lgbtq_positive


def test_positive_tag_values():
    pois = pd.DataFrame({"lgbtq": ["primary", "welcome", "friendly", "only", "yes"]})

    assert is_lgbtq_positive(pois).tolist() == [True] * 5


def test_no_or_missing_is_not_positive():
    pois = pd.DataFrame({"lgbtq": ["no", None]})

    assert is_lgbtq_positive(pois).tolist() == [False, False]


def test_one_positive_tag_is_enough():
    pois = pd.DataFrame({
        "lgbtq": [None, None],
        "lgbtq:gay": ["primary", "no"],
        "gay": [None, "yes"],
    })

    assert is_lgbtq_positive(pois).tolist() == [True, True]


def test_source_without_lgbtq_tags():
    pois = pd.DataFrame({"name": ["Museum A", "Cafe B"]})

    assert is_lgbtq_positive(pois).tolist() == [False, False]


def test_keeps_the_poi_index():
    pois = pd.DataFrame({"lgbtq": ["primary", None]}, index=[7, 3])

    assert is_lgbtq_positive(pois).index.tolist() == [7, 3]
