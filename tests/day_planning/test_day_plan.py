"""
This file will test the DayPlan class using pytest.
"""
import pytest
from berlin_day_planner.day_planning.domain.day_plan import DayPlan

@pytest.fixture
def day_plan():
    return DayPlan(
        pois = [],
        stops = []
    )
def test_init_day_plan(day_plan):
    assert day_plan.pois == []
    assert day_plan.stops == []