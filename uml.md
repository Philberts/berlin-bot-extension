```mermaid
classDiagram
    direction LR
    class LLMClient {
        +string provider
        +model
        +base_url
        - _api_key or _secret
        
        +build_context()

        +stream_answer()*
    }
    class OpenAICompatibleClient {
        stream_answer()

    }
    LLMClient <|-- OpenAICompatibleClient
    class AnthropicClient {
        stream_answer()

    }
    LLMClient <|-- AnthropicClient
    class Map {
        +pois pd.Dataframe
    }
    class POI {
        +int osm_id
        +dict data 
        +str name = data['name]
        +str amenity = data['amenity]
        +float lat = data['lat]
        +float lon = data['lon]
        get_row_data() -> dict
    }
    Map <-- POI
    class DayPlanner{
        +list current_pois
        +amount_nearest_neighbors:int
        +get_nearest_neighbors()
        +add()
        +remove()
        +reorder()
    }
    DayPlanner <-- POI
```