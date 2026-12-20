"""
Contains the class DayPlanner. Detail will follow.
This all follows Test Driven Development. We first write tests, before we
code anything here.
"""

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.data_preparation.application.prepared_source import PreparedSource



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

    def __init__(self, stops: list[POI] | None = None, n_neighbors: int = 5) -> None:
        self.stops = stops if stops is not None else []
        self.n_neighbors = n_neighbors

    def add(self, poi: POI) -> None:
        """Appends POIs to the DayPlan.stops list. Allows duplicate entries"""
        if not isinstance(poi, POI):
            raise TypeError("Stops that are added to DayPlan must be of type POI")
        self.stops.append(poi)

    def remove(self, index: int) -> None:
        """Removes a POI from DayPlan.stops list, according to index given"""
        if not isinstance(index, int):
            raise TypeError("Index must be of type int")
        if index < 0 or index >= len(self.stops):
            raise IndexError("Index is outside the stops list")
        self.stops.pop(index)

    def clear_plan(self) -> None:
        """Empty the DayPlan.stops list"""
        self.stops.clear()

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

    def get_nearest_neighbors(self, poi: POI, current_poi_selection: ExplorationResult):
        pass


    def export(self):
        pass
