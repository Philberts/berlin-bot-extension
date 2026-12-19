"""
Contains the class DayPlanner. Detail will follow.
This all follows Test Driven Development. We first write tests, before we 
code anything here.
"""
from berlin_day_planner.data_preparation.domain.poi import POI

class DayPlan:
    """
    According to initial class diagram:
    -stops : list~POI~
    +add(poi)
    +remove(poi)
    +add_route(route : Route)
    +find_nearest_neighbors(origin, limit) list~POI~
    +reorder(poi, target_pos)
    +clear_plan()
    """
    def __init__(self, stops: list[POI] = []):
        self.stops = stops

    def add(self, poi:POI) -> None:
        """Appends POIs to the DayPlan.stops list"""
        if isinstance(poi, POI):
            self.stops.append(poi)
        else:
            raise (TypeError, "Stops that are added to DayPlan must be of type POI")

    def remove(self, poi:POI) -> None:
        """Removes a given POI from DayPlan.stops list"""
        if isinstance(poi, POI):
            self.stops.remove(poi)
        else:
            raise (TypeError, "Stops that are removed from DayPlan must be of type POI")

    def clear_plan(self) -> None:
        """Empty the DayPlan.stops list"""
        self.stops = []
        