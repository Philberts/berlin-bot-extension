
# Layer Map

## Data Preparation

| Function / module | Target file | Split needed? |
|---|---|---|
| `POI` | `data_preparation/domain/poi.py` | No — framework-independent domain model. |
| `QualityReport` | `data_preparation/domain/quality_report.py` | No — immutable Value Object representing numerical quality metrics. |
| `QualityReport.generate()`: quality rules and metrics | `data_preparation/domain/quality_report.py` | Yes — evaluate quality rules using framework-independent data. |
| `QualityReport.generate()`: reprojection and proximity searches | `data_preparation/infrastructure/spatial.py` | Yes — extract GeoPandas operations into `find_nearby_named_pairs()`. |
| `QualityReport.generate()`: geographical input conversion | `data_preparation/infrastructure/quality_report_adapter.py` | Yes — extract coordinates and convert GeoDataFrames into pandas DataFrames. |
| `QualityReport.to_dataframe()` | `data_preparation/domain/quality_report.py` | No — format numerical quality metrics using pandas. |
| `assign_area()` | `data_preparation/infrastructure/spatial.py` | No internal split — relocate spatial joins to infrastructure. |
| `DataPreparator.load_points()` | `data_preparation/infrastructure/data_preparator.py` | No internal split — coordinate technical data loading through `data_loader`. |
| `DataPreparator.load_pois()` | `data_preparation/infrastructure/data_preparator.py` | No internal split — convert external dataset records into POI domain objects. |
| `DataPreparator.prepare_source()`: data preparation workflow | `data_preparation/infrastructure/data_preparator.py` | No internal split — coordinate technical preparation in infrastructure. |
| `DataPreparator.prepare_source()`: geographical processing | `data_preparation/infrastructure/spatial.py` | Yes — delegate geographical area assignments and proximity searches to spatial functions. |
| `DataPreparator.prepare_source()`: quality reporting | `data_preparation/infrastructure/quality_report_adapter.py` | Yes — delegate input conversion to the adapter and quality rules to the domain. |
| `PreparedSource` | `data_preparation/infrastructure/prepared_source.py` | No internal split — retain GeoDataFrames in a technical infrastructure DTO. |
| `load_osm_points()` | `data_preparation/infrastructure/data_loader.py` | No — CSV loading and geometry creation belong to infrastructure. |
| `load_areas()` | `data_preparation/infrastructure/data_loader.py` | No — loading geographical polygons belongs to infrastructure. |
| `fetch_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — external OSM API access belongs to infrastructure. |
| `transform_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — geographical transformation and reprojection belong to infrastructure. |
| `save_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — CSV persistence belongs to infrastructure. |
| `download_source()` | `data_preparation/infrastructure/osm_downloader.py` | No — coordinate the technical download workflow. |
| `write_info()` | `data_preparation/infrastructure/download_metadata.py` | No — writing download metadata belongs to infrastructure. |
| `download_date()` | `data_preparation/infrastructure/download_metadata.py` | No — reading download metadata belongs to infrastructure. |
| `download_osm.py` | `download_osm.py` | No — command-line entry point for OSM downloads. |
| `core.methods.load_osm_points()`: Streamlit caching | `core/methods.py` | No — caching belongs to the interface layer. |
| `core.methods.prepare_source()`: Streamlit caching and result presentation | `core/methods.py` | Yes — retain interface responsibilities and separate dependency construction. |
| `core.methods.prepare_source()`: dependency construction | `main.py` | Yes — integrate dependency construction into the composition root as part of the shared application integration. |

## Day Planning

| Function / module | Target file | Split needed? |
|---|---|---|
|`nearest_day_planner_places`|`day_planning/application/`get_nearest_neighbors.py|**No.** Does not act on the DayPlan object, stateless, just returns 5 nearest places, based on a selection of places and a target -> Possible to think about putting it in Map Exploration|
| `day_planner_distance` (old function; now represented by the `TravelEstimator` protocol and `TravelEstimate`) | `day_planning/domain/travel.py` | No — defines the domain-facing contract and result for estimating travel, without depending on coordinate-transformation libraries. |
| `day_planner_distance` (old function; straight-line adapter implementation) | `day_planning/infrastructure/straight_line_estimator.py` | No — `StraightLineEstimator` implements `TravelEstimator`; uses `pyproj` to transform coordinates and calculates straight-line distance and estimated walking duration. |
|`day_plan_table`|`day_planning/presentation/`day_plan_table.py|**No**, it is for the ChatAssistant. Just reads out the DayPlan object and formats it.|
|`render_day_planner`|`day_planning/presentation`/streamlit_view.py| **Yes, mixes UI and domain logic.** This function **implicitly** holds the methods to `add` and  `reset` the dayplan. There is need for a DayPlan class that takes these responsibilities in `day_planning/domain/`day_plan.py. Besides that, the actual UI-Widget of the day_planner should go to files stated in the previous cell.|