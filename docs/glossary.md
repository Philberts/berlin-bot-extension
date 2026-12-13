# Glossary

Shared terms of the Queer Day Planner OSM Project, used on the Event Storming board, in the diagrams and in the code.
"Name in code" is the planned name after the restructuring.

| Term | Meaning | Name in code (planned) |
|---|---|---|
| POI | A place from OSM with name, category and coordinates. | `POI` |
| DataSource | A downloaded and cleaned OSM dataset that the app loads. | `DataSource` |
| Quality Report | An overview of data problems such as duplicates or missing values. | `QualityReport` |
| Map Selection | The user's current choice of data source, area unit and category. | `MapSelection` |
| Indicator | The number of POIs in an area (the only indicator the app shows). | `Indicator`, `calculate_indicator()` |
| Category | A kind of POI used to filter the map, e.g. bar or museum. | `filter_category()` |
| Chat Context | The summary of the current map and DayPlan that is sent to the LLM with each question. | `build_context()` |
| DayPlan | A user's list of POIs to visit in one day. | `DayPlan` |
| Nearest Neighbours | The POIs closest to a chosen POI. | `find_nearest_neighbors()` |
| Route | The path and distance between consecutive POIs of the DayPlan. | `Route`, `calculate_route()` |
