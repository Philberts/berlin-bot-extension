In this file Everything shall be documented that happens when refactzoring old logic 
into the new bounded context berlin_day_planner/day_planning.

This especially means changes to the class_diagram.

DayPlan:
- method add() to append POIs to the DayPlan.stops + tests for it
- method remove() to remove POI from DayPlan.stops + tests for it
- method clear_plan() to empty all POIs from DayPlan.stops + tests for it
- method reorder() to move a POI into a target position