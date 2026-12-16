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
    """
    def __init__(self, stops: list[POI] = []):
        self.stops = stops