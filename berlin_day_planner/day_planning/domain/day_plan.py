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

    def __init__(self, stops: list[POI] | None = None) -> None:
        self.stops = stops if stops is not None else []

    def add(self, poi: POI) -> None:
        """Appends POIs to the DayPlan.stops list. Allows duplicate entries"""
        if not isinstance(poi, POI):
            raise TypeError("Stops that are added to DayPlan must be of type POI")
        self.stops.append(poi)

    def remove(self, poi: POI) -> None:
        """Removes a given POI from DayPlan.stops list"""
        if not isinstance(poi, POI):
            raise TypeError("Stops that are removed from DayPlan must be of type POI")
        elif poi not in self.stops:
            raise ValueError("POI that shall be removed is not in stops list")
        self.stops.remove(poi)

    def clear_plan(self) -> None:
        """Empty the DayPlan.stops list"""
        self.stops = []

    def reorder(self, poi: POI, target_pos: int):
        """Moves a POI from DayPlan.stops into a given target position"""
        if not isinstance(poi, POI):
            raise TypeError("POIs to be reordered in DayPlan must be of type POI")
        if not isinstance(target_pos, int):
            raise TypeError("Target position for reordering must be of type int")
        if target_pos < 0:
            raise ValueError("Target position must be non-negative")
        if target_pos > (len(self.stops) - 1):
            raise IndexError("Cannot reorder into a position that exceeds the list")
        if poi not in self.stops:
            raise ValueError("POI that shall be reordered is not in stops list")
        # Find index of start_poi
        idx = self.stops.index(poi)
        # Pop element from stops list
        poi = self.stops.pop(idx)
        # Insert Element at target position
        self.stops.insert(target_pos, poi)
