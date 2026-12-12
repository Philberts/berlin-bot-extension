```mermaid
classDiagram
    direction TB

    class StreamlitApp {
        -config : AppConfig
        +run()
        -select_source() DataSource
        -select_filters()
        -show_table_and_quality()
    }

    class AppConfig {
        +sources : list~DataSource~
        +llm_providers : list~LLMProviderSpec~
        +areas
        +crs_metric
        +dup_distance_m
    }
    class DataSource {
        +label : str
        +file : str
        +tags : dict
        +subcat : str
        +visible : bool
    }
    class MapSelection {
        +source : DataSource
        +area_unit : str
        +category : str
        +indicator : Indicator
        +map_type : str
    }
    class Indicator {
        +name : str
        +value : float
        +calculate_indicator(points, areas) float
    }
    class LLMProviderSpec {
        +name : str
        +base_url : str
        +model : str
        +secret_name : str
    }

    class OsmDownloader {
        +download(source : DataSource)
        +write_download_date(source)
    }
    class DataPreparator {
        +load_areas(file, key) GeoDataFrame
        +load_points(source : DataSource) GeoDataFrame
        +assign_area(points, areas, key)
        +prepare_source(source : DataSource)
    }
    class QualityReporter {
        +build_report(points, areas, subcat) DataFrame
    }
    class QualityReport {
        +checks : list
        +to_dataframe() DataFrame
    }

    class CategoryFilter {
        +options(points, col, n) list
        +apply(points, col, category)
        +filter_category(points, col, category)
    }
    class MapBuilder {
        +build(points, agg, map_type, key, colors)
    }

    class POI {
        +osm_id : str
        +name : str
        +kind : str
        +lat : float
        +lon : float
        +opening_hours : str
        +wheelchair : str
        +is_cultural() bool
    }
    class DayPlan {
        -places : list~POI~
        -stops : list~POI~
        +find_nearest_neighbors(origin, limit) list~POI~
        +distance(a, b) float
        +add(poi)
        +reset()
        +to_table() DataFrame
        +remove(poi)
        +reorder()
    }
    class Route {
        +stops : list~POI~
        +distance_m : float
        +calculate_route() float
    }
    class DayPlannerView {
        +render() DataFrame
    }

    class ChatContextBuilder {
        +build(dashboard_state, day_plan) str
        +build_context(dashboard_state, day_plan) str
        -place_list(points) str
        -day_plan_text(plan) str
    }
    class ChatAssistant {
        -spec : LLMProviderSpec
        -history : list
        +stream_answer(question, context)
    }
    class ChatView {
        +render(context)
    }

    AppConfig *-- DataSource
    AppConfig *-- LLMProviderSpec
    MapSelection *-- DataSource
    MapSelection *-- Indicator

    StreamlitApp --> AppConfig
    StreamlitApp --> DataPreparator
    StreamlitApp --> CategoryFilter
    StreamlitApp --> MapBuilder
    StreamlitApp *-- DayPlannerView
    StreamlitApp *-- ChatView

    OsmDownloader --> DataSource : downloads
    DataPreparator --> DataSource : reads file of
    DataPreparator --> QualityReporter
    QualityReporter ..> QualityReport : returns

    DataPreparator ..> POI : creates
    DayPlan o-- POI
    DayPlan *-- Route
    DayPlannerView --> DayPlan
    DayPlan ..> DataPreparator : gets LGBTQ+ and Culture points

    ChatView --> ChatContextBuilder
    ChatView --> ChatAssistant
    ChatAssistant --> LLMProviderSpec
    ChatContextBuilder ..> DayPlan : reads plan

```