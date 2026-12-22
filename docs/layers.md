
# Layer Map

| Function / module | Target file | Split needed? |
|---|---|---|
| `POI` | `data_preparation/domain/poi.py` | No — already a framework-independent domain model. |
| `QualityReport` | `data_preparation/domain/quality_report.py` | No — retain the immutable value object representing numerical quality metrics. |
| `QualityReport.generate()`: quality rules and metrics | `data_preparation/domain/quality_report.py` | Yes — keep quality rules and calculations independent of geographical frameworks. |
| `QualityReport.generate()`: reprojection and spatial calculations | `data_preparation/infrastructure/spatial.py` | Yes — move GeoPandas operations to infrastructure. |
| `QualityReport.to_dataframe()` | `data_preparation/domain/quality_report.py` | No — pandas is permitted in the domain. Formatting is applied when displaying the report. |
| `assign_area()` | `data_preparation/infrastructure/spatial.py` | No internal split — move the function because spatial joins require GeoPandas. |
| `DataPreparator.load_points()` | `data_preparation/infrastructure/data_loader.py` | Yes — geographical dataset loading must remain outside the application layer. |
| `DataPreparator.load_pois()`: data conversion | `data_preparation/infrastructure/data_loader.py` | Yes — convert external dataset records into POI domain objects in infrastructure. |
| `DataPreparator.prepare_source()`: orchestration | `data_preparation/application/data_preparator.py` | Yes — coordinate the preparation workflow without importing infrastructure directly. |
| `DataPreparator.prepare_source()`: geographical preparation | `data_preparation/infrastructure/spatial.py` | Yes — keep geographical area assignments and spatial processing in infrastructure. |
| `PreparedSource` | `data_preparation/application/prepared_source.py` | No internal split — replace GeoDataFrame attributes with framework-independent data. |
| `load_osm_points()` | `data_preparation/infrastructure/data_loader.py` | No — CSV loading and geometry creation already belong to infrastructure. |
| `load_areas()` | `data_preparation/infrastructure/data_loader.py` | No — loading geographical polygons already belongs to infrastructure. |
| `fetch_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — external OSM API access belongs to infrastructure. |
| `transform_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — geographical transformation and reprojection already belong to infrastructure. |
| `save_osm_features()` | `data_preparation/infrastructure/osm_downloader.py` | No — CSV persistence belongs to infrastructure. |
| `download_source()` | `data_preparation/infrastructure/osm_downloader.py` | No — the existing download workflow can be retained. |
| `write_info()` | `data_preparation/infrastructure/download_metadata.py` | No — writing download metadata belongs to infrastructure. |
| `download_date()` | `data_preparation/infrastructure/download_metadata.py` | No — reading download metadata belongs to infrastructure. |
| `download_osm.py` | `download_osm.py` | No — retain as the command-line entry point for OSM downloads. |
| `core.methods.load_osm_points()`: Streamlit caching | `core/methods.py` | No — caching belongs to the interface layer. |
| `core.methods.prepare_source()`: Streamlit caching and result presentation | `core/methods.py` | Yes — retain interface responsibilities and remove dependency construction. |
| `core.methods.prepare_source()`: dependency construction | `main.py` | Yes — move dependency construction to the composition root. |
