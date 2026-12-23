from dataclasses import dataclass

from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.travel import TravelEstimator

HEADERS = (
    "Stop",
    "Name",
    "Kind",
    "Lat",
    "Lon",
    "Distance from previous (m)",
    "Travel time from previous (min)",
)


@dataclass(frozen=True, slots=True)
class StopRow:
    """Turn stops in the DayPlan into a row for exporting."""

    stop: int
    name: str
    kind: str
    lat: float
    lon: float
    distance_from_previous_m: int | None
    travel_time_from_previous_min: int | None

    def as_tuple(self) -> tuple[int, str, str, float, float, int | None, int | None]:
        return (
            self.stop,
            self.name,
            self.kind,
            self.lat,
            self.lon,
            self.distance_from_previous_m,
            self.travel_time_from_previous_min,
        )


def build_rows(plan: DayPlan, estimate_travel: TravelEstimator) -> list[StopRow]:
    rows: list[StopRow] = []
    previous = None
    for number, poi in enumerate(plan.stops, start=1):
        distance_m = travel_time_min = None
        if previous is not None:
            # directly call the TravelEstimator object
            estimate = estimate_travel(previous, poi)
            distance_m = round(estimate.distance_m)
            travel_time_min = round(estimate.duration_s / 60)
        rows.append(
            StopRow(
                number,
                poi.name,
                poi.kind,
                poi.lat,
                poi.lon,
                distance_m,
                travel_time_min,
            )
        )
        previous = poi
    return rows
