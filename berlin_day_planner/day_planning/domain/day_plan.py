"""Day planning for Berlin points of interest (POIs).

Provides the DayPlan class, developed using Test-Driven Development:
tests are written before the implementation.
"""

from berlin_day_planner.data_preparation.domain.poi import POI


class DayPlan:
    """An ordered list of POIs to visit in one day.

    Attributes:
        stops: The planned POIs in visiting order. Duplicates are allowed.
    """

    def __init__(self, stops: list[POI] | None = None) -> None:
        """Initialize the day plan.

        Args:
            stops: Initial list of POIs. The list is used directly, not
                copied. Defaults to an empty list.
        """
        self.stops = stops if stops is not None else []

    def add(self, poi: POI) -> None:
        """Append a POI to the end of the plan.

        Args:
            poi: The POI to add. Duplicates are allowed.

        Raises:
            TypeError: If poi is not a POI.
        """
        if not isinstance(poi, POI):
            raise TypeError("Stops that are added to DayPlan must be of type POI")
        self.stops.append(poi)

    def remove(self, index: int) -> None:
        """Remove the POI at the given index.

        Args:
            index: Zero-based position of the stop. Negative values are
                not allowed.

        Raises:
            TypeError: If index is not an int.
            IndexError: If index is outside the stops list.
        """
        if not isinstance(index, int):
            raise TypeError("Index must be of type int")
        if index < 0 or index >= len(self.stops):
            raise IndexError("Index is outside the stops list")
        self.stops.pop(index)

    def clear_plan(self) -> None:
        """Remove all stops from the plan."""
        self.stops.clear()

    def reorder(self, poi: POI, target_pos: int):
        """Move a POI to a new position in the plan.

        If the POI occurs more than once, only the first occurrence is moved.

        Args:
            poi: The POI to move.
            target_pos: Zero-based position the POI should end up at.

        Raises:
            TypeError: If poi is not a POI or target_pos is not an int.
            ValueError: If target_pos is negative or poi is not in the plan.
            IndexError: If target_pos is past the last position.
        """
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


# TODO: Implement Routing,using actual libraries for Routing
