import dataclasses

import pytest

from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)


def test_map_selection_defaults_to_all_categories():
    selection = MapSelection(source_label="LGBTQ+ places", area_key="PLZ")

    assert selection.category == "All"


def test_map_selection_is_immutable():
    selection = MapSelection(source_label="Culture", area_key="Bezirk")

    with pytest.raises(dataclasses.FrozenInstanceError):
        selection.category = "museum"


def test_map_selection_rejects_unknown_area_key():
    with pytest.raises(ValueError):
        MapSelection(source_label="Culture", area_key="Ortsteil")

def test_changing_selection():
    selection = MapSelection("Culture", "PLZ")
    changed = dataclasses.replace(selection, category="museum")

    assert changed.category == "museum"
    assert selection.category == "All"