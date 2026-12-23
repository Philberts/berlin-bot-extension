import pandas as pd

from berlin_day_planner.day_planning.application.export_rows import build_rows
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.travel import TravelEstimator


def day_plan_table(
    day_plan: DayPlan, travel_estimator: TravelEstimator
) -> pd.DataFrame:
    """The stops of the day plan as a table (for the chat assistant)."""
    if not isinstance(day_plan, DayPlan):
        raise TypeError("Can only create table based on a DayPlan object")

    rows = build_rows(day_plan, travel_estimator)
    table = pd.DataFrame(
        {
            "stop": [row.stop for row in rows],
            "name": [row.name for row in rows],
            "kind": [row.kind for row in rows],
            "lat": [row.lat for row in rows],
            "lon": [row.lon for row in rows],
            "distance_from_previous_m": pd.array(
                [row.distance_from_previous_m for row in rows],
                dtype="Int64",
            ),
            "travel_time_from_previous_min": pd.array(
                [row.travel_time_from_previous_min for row in rows],
                dtype="Int64",
            ),
        }
    )
    return table
