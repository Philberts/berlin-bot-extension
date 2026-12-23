import pytest

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.infrastructure.straight_line_estimator import (
    WALKING_PACE_M_S,
    StraightLineEstimator,
)


def test_straight_line_estimator():
    straight_estimator = StraightLineEstimator()
    south = POI("node", "1", "South", "test", lat=52.500, lon=13.400)
    north = POI("node", "2", "North", "test", lat=52.501, lon=13.400)

    estimate = straight_estimator(south, north)
    distance = estimate.distance_m
    travel_time = estimate.duration_s

    assert distance == pytest.approx(111.2, abs=1.0)
    assert travel_time == round(111.2 / WALKING_PACE_M_S)
    with pytest.raises(TypeError):
        straight_estimator(south, "Not a POI")  # type:ignore
