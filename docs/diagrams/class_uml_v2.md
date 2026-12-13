# Class Diagram (variant: app coordinates the routing)

Same as `class_uml.md`, except: `RoutingService` is added, `Route` only holds data, and `DayPlan` stores
routes with `add_route()`. To stay at 8 classes, `DataSource` is left out: `DataPreparator` takes the
data source label directly. The app asks the RoutingService for a route and hands it to the DayPlan, so the
domain classes (`DayPlan`, `Route`, `POI`) never call the network.

```mermaid
classDiagram
    direction TB

    class StreamlitApp {
        +run()
    }
    class DataPreparator {
        +load_points(source_label : str) GeoDataFrame
        +prepare_source(source_label : str)
    }
    class POI {
        +osm_id : str
        +name : str
        +kind : str
        +lat : float
        +lon : float
    }
    class DayPlan {
        -stops : list~POI~
        +add(poi)
        +remove(poi)
        +add_route(route : Route)
        +find_nearest_neighbors(origin, limit) list~POI~
    }
    class Route {
        +stops : list~POI~
        +path : list
        +distance_m : float
    }
    class RoutingService {
        +calculate_route(from_poi : POI, to_poi : POI) Route
    }
    class ChatContextBuilder {
        +build_context(dashboard_state, day_plan) str
    }
    class ChatAssistant {
        -history : list
        +stream_answer(question, context)
    }

    StreamlitApp --> DataPreparator : loads data via
    StreamlitApp *-- DayPlan
    StreamlitApp --> RoutingService : requests routes
    StreamlitApp --> ChatContextBuilder
    StreamlitApp --> ChatAssistant

    DataPreparator ..> POI : creates
    DayPlan o-- POI
    DayPlan *-- Route
    RoutingService ..> Route : creates
    DayPlan ..> DataPreparator : gets LGBTQ+ and Culture points
    ChatContextBuilder ..> DayPlan : reads plan
```
