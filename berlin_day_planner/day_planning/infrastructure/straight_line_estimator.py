import math

from pyproj import Transformer

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.domain.travel import (
    TravelEstimate,
    TravelEstimator,
)
from berlin_day_planner.shared.shared_constants import GEO_CRS, METRIC_CRS

_TO_METRIC = Transformer.from_crs(GEO_CRS, METRIC_CRS, always_xy=True)
WALKING_PACE_M_S = 1.3  # about walking pace


class StraightLineEstimator(TravelEstimator):
    """Adapter to TravelEstimator Protocol for straight lines"""

    def __init__(self, speed_m_per_s: float = WALKING_PACE_M_S) -> None:
        self._speed_m_per_s = speed_m_per_s

    def __call__(self, from_poi: POI, to_poi: POI) -> TravelEstimate:
        if not (isinstance(from_poi, POI) and isinstance(to_poi, POI)):
            raise TypeError("Only travel estimations between types POI possible")
        x1, y1 = _TO_METRIC.transform(from_poi.lon, from_poi.lat)
        x2, y2 = _TO_METRIC.transform(to_poi.lon, to_poi.lat)
        distance = math.hypot(x2 - x1, y2 - y1)
        return TravelEstimate(distance, round(distance / self._speed_m_per_s))
