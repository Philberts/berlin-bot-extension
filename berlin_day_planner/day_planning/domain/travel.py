from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

from berlin_day_planner.data_preparation.domain.poi import POI


@dataclass(frozen=True)
class TravelEstimate:
    distance_m: float
    duration_s: int


class TravelEstimator(Protocol):
    """Estimates the travel between two POIs."""

    @abstractmethod
    def __call__(self, from_poi: POI, to_poi: POI) -> TravelEstimate: ...
