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
        -pd.Dataframe _pois_df  # if lazy instantiating and working with 
        pandas is wanted, otherwise at the start instantiate all POIs and put them in a list
        alternative: +list pois_lst 

        +get_poi() -> POI
        +pois_from_category() -> list[POI]

    }
    class POI {
        +int osm_id
        +dict data = _get_row_data()
        +str name = data['name]
        +str amenity = data['amenity]
        +str opening_hours
        +str operator
        +Enum wheelchair_access (yes, no, limited, ?)
        +int postcode 
        +float lat = data['lat]
        +float lon = data['lon]
        _get_row_data() -> dict
        is_cultural_amenity() -> bool
        _parse_opening_hours() -> datetime
    }
    Map <-- POI
    class DayPlanner{
        +list current_pois
        +int amount_nearest_neighbors
        +get_nearest_neighbors()
        +add()
        +remove()
        +reorder()
    }
    DayPlanner <-- POI
```