from dataclasses import dataclass

from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.distance import distance_between_pois

HEADERS = ("Stop", "Name", "Kind", "Lat", "Lon", "Distance from previous (m)")


@dataclass(frozen=True, slots=True)
class StopRow:
    """Turn stops in the DayPlan into a row for exporting."""

    stop: int
    name: str
    kind: str
    lat: float
    lon: float
    distance_from_previous_m: int | None

    def as_tuple(self) -> tuple[int, str, str, float, float, int | None]:
        return (
            self.stop,
            self.name,
            self.kind,
            self.lat,
            self.lon,
            self.distance_from_previous_m,
        )


def build_rows(plan: DayPlan) -> list[StopRow]:
    rows: list[StopRow] = []
    for i, poi in enumerate(plan.stops):
        distance = (
            None if i == 0 else round(distance_between_pois(plan.stops[i - 1], poi))
        )
        rows.append(StopRow(i + 1, poi.name, poi.kind, poi.lat, poi.lon, distance))
    return rows
