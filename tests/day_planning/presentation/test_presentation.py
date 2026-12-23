import pandas as pd

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.infrastructure.straight_line_estimator import (
    StraightLineEstimator,
)
from berlin_day_planner.day_planning.presentation.day_plan_table import day_plan_table

COLUMNS = [
    "stop",
    "name",
    "kind",
    "lat",
    "lon",
    "distance_from_previous_m",
    "travel_time_from_previous_min",
]


def test_day_plan_table_with_stops(cafe_poi: POI, bar_poi: POI) -> None:
    # Duplicates are allowed, so the cafe appears twice: cafe -> bar -> cafe
    plan = DayPlan(stops=[cafe_poi, bar_poi, cafe_poi])
    travel_estimator = StraightLineEstimator()

    table = day_plan_table(plan, travel_estimator)

    assert list(table.columns) == COLUMNS
    assert table["stop"].tolist() == [1, 2, 3]
    assert table["name"].tolist() == [cafe_poi.name, bar_poi.name, cafe_poi.name]
    assert table["kind"].tolist() == ["cafe", "kinddd", "cafe"]

    distances = table["distance_from_previous_m"]
    assert pd.isna(distances.iloc[0])  # first stop has no predecessor
    assert (distances.iloc[1:] > 0).all()
    # cafe -> bar and bar -> cafe are the same leg, so the values must match
    assert distances.iloc[1] == distances.iloc[2]

    travel_times = table["travel_time_from_previous_min"]
    assert pd.isna(travel_times.iloc[0])  # first stop has no predecessor
    assert (travel_times.iloc[1:] > 0).all()
    # cafe -> bar and bar -> cafe are the same leg, so the values must match
    assert travel_times.iloc[1] == travel_times.iloc[2]
