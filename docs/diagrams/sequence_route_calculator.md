# Sequence Diagram: Route Calculator (Priority 1)

Scenario: the user adds a POI to the DayPlan, the walking route from the previous stop is calculated
and shown on the map.

```mermaid
sequenceDiagram
    actor User
    participant App as StreamlitApp
    participant Plan as DayPlan
    participant RS as RoutingService
    participant API as Routing API (external)
    participant Route
    participant View as DayPlanView

    User->>App: choose next POI, click "Add next stop"
    App->>Plan: add(poi)
    Plan->>Plan: check POI is not already in the plan
    Plan-->>App: updated DayPlan

    App->>RS: calculate_route(previous_poi, poi)
    RS->>API: HTTP request (coordinates)
    API-->>RS: path + distance (JSON)
    RS->>Route: create Route(stops, path, distance_m)
    RS-->>App: Route
    App->>Plan: add_route(route)

    App->>Plan: find_nearest_neighbors(poi, 5)
    Plan-->>App: next POI suggestions

    App->>View: from_plan(day_plan)
    View-->>App: stops with distances, route lines
    App-->>User: list of stops, map with route, next suggestions
```

DayPlanView (read model) is not part of the class diagram. All other names follow the class diagram and
the glossary.
