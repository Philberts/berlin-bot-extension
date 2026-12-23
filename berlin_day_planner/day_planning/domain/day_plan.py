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

    def reorder(self, from_index: int, to_index: int) -> None:
        """Move the stop at one index to another position in the plan.

        Args:
            from_index: Zero-based position of the stop to move.
            to_index: Zero-based position the stop should end up at.

        Raises:
            TypeError: If either index is not an int.
            IndexError: If either index is outside the stops list.
        """
        if not isinstance(from_index, int) or not isinstance(to_index, int):
            raise TypeError("Indices must be of type int")
        if not (0 <= from_index < len(self.stops)):
            raise IndexError("From index is outside the stops list")
        if not (0 <= to_index < len(self.stops)):
            raise IndexError("To index is outside the stops list")
        self.stops.insert(to_index, self.stops.pop(from_index))


# TODO: Implement Routing,using actual libraries for Routing
