```mermaid
classDiagram
    direction TB

    class StreamlitApp {
        +run()
    }
    class DataSource {
        +label : str
        +file : str
    }
    class DataPreparator {
        +load_points(source : DataSource) GeoDataFrame
        +prepare_source(source : DataSource)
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
        +find_nearest_neighbors(origin, limit) list~POI~
    }
    class Route {
        +stops : list~POI~
        +distance_m : float
        +calculate_route() float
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
    StreamlitApp --> ChatContextBuilder
    StreamlitApp --> ChatAssistant

    DataPreparator --> DataSource : reads
    DataPreparator ..> POI : creates
    DayPlan o-- POI
    DayPlan *-- Route
    DayPlan ..> DataPreparator : gets LGBTQ+ and Culture points
    ChatContextBuilder ..> DayPlan : reads plan
```