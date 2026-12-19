"""
This file will test the DayPlan class using pytest.
"""
import pytest
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.data_preparation.domain.poi import POI

@pytest.fixture
def bar_poi():
    return  POI(    
        osm_type = "bar",
        osm_id = "abcdefg",
        name = "CoolBar",
        kind = "kinddd",
        lat = 35.5,
        lon = 40.2
    )

@pytest.fixture
def day_plan(bar_poi:POI):
    return DayPlan(stops=[bar_poi])

def test_init_day_plan(day_plan: DayPlan, bar_poi:POI):
    """Test initialization of DayPlan with a POI"""
    assert day_plan.stops == [bar_poi]

def test_add(bar_poi:POI):
    day_plan = DayPlan()
    day_plan.add(bar_poi)
    # successfully add it
    assert (bar_poi in day_plan.stops) == True
    # reassure length of stops is now 1
    assert len(day_plan.stops) == 1
    # explicity fail adding of objects that are not POI
    with pytest.raises(TypeError):
        day_plan.add(["bar", "abd"]) # type:ignore