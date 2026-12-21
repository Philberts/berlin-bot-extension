import pandas as pd

from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.distance import distance_between_pois


def day_plan_table(day_plan: DayPlan) -> pd.DataFrame:
    """The stops of the day plan as a table (for the chat assistant)."""
    if not isinstance(day_plan, DayPlan):
        raise TypeError("Can only create table based on a DayPlan object")
    columns = ["stop", "name", "kind", "lat", "lon", "distance_from_previous_m"]
    if not day_plan.stops:
        return pd.DataFrame(columns=columns)

    table = pd.DataFrame(
        {
            "stop": range(1, len(day_plan.stops) + 1),
            "name": [p.name for p in day_plan.stops],
            "kind": [p.kind for p in day_plan.stops],
            "lat": [p.lat for p in day_plan.stops],
            "lon": [p.lon for p in day_plan.stops],
        }
    )
    # First stop has no predecessor -> NA; the rest are leg distances
    legs = [
        round(distance_between_pois(a, b))
        for a, b in zip(day_plan.stops, day_plan.stops[1:], strict=False)
    ]
    table["distance_from_previous_m"] = pd.array([pd.NA, *legs], dtype="Int64")
    return table
