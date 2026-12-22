
# Data Preparation

## 1. Scope and Responsibilities

The Data Preparation bounded context provides OpenStreetMap (OSM) data
and quality information to Map Exploration and Day Planning.

Its responsibilities are:

- Download, transform and store OSM datasets.
- Load POIs and geographical area geometries.
- Assign postal codes (PLZ) and districts (Bezirk) to POIs.
- Evaluate data quality.
- Provide geographical data and POI domain objects.
- Maintain download metadata.

Normal Streamlit operation uses local datasets without requiring OSM API requests.

## 2. Architecture

The bounded context follows Domain-Driven Design and Clean Architecture
principles, separating domain rules from technical data preparation.

| Layer | Responsibility |
|---|---|
| Domain | POI model, quality rules and numerical quality metrics. |
| Application | Reserved for independent use cases when required. |
| Infrastructure | Data acquisition, loading, spatial processing, data conversion and persistence. |

```text
data_preparation/
├── application/
├── domain/
│   ├── poi.py
│   └── quality_report.py
├── infrastructure/
│   ├── data_loader.py
│   ├── data_preparator.py
│   ├── prepared_source.py
│   ├── spatial.py
│   ├── quality_report_adapter.py
│   ├── osm_downloader.py
│   └── download_metadata.py
└── README.md
```

### Package Diagram

```mermaid
flowchart TD
    UI["Application Interface"]

    subgraph DP["Data Preparation"]
        INF["Infrastructure"]
        DOM["Domain"]
    end

    UI -.-> INF
    INF -.-> DOM
```

Data Preparation acts as a data provider for other bounded contexts.
Consumer-specific ports can be defined by the contexts that require them.

The domain is independent of GeoPandas, Shapely, OSMnx, Streamlit
and project configuration.

### Class Diagram

```mermaid
classDiagram
    class DataPreparator {
        -dict _config
        +load_points(source_label) GeoDataFrame
        +load_pois(source_label) list~POI~
        +prepare_source(source_label) PreparedSource
    }

    class POI {
        +str osm_type
        +str osm_id
        +str name
        +str kind
        +float lat
        +float lon
        +str place_id
    }

    class PreparedSource {
        +GeoDataFrame points
        +GeoDataFrame plz
        +GeoDataFrame districts
        +QualityReport quality
    }

    class QualityReport {
        <<Value Object>>
        +int n_objects
        +int n_without_name
        +int n_near_duplicates
        +int n_outside_plz
        +int n_implausible_coordinates
        +generate() QualityReport
        +to_dataframe() DataFrame
    }

    DataPreparator ..> POI : creates
    DataPreparator ..> PreparedSource : returns
    PreparedSource --> QualityReport : contains
```

The diagram presents the main classes and selected quality metrics.

## 3. Domain Models

| Model | Responsibility |
|---|---|
| `POI` | Represents an OSM place with identity, name, category and coordinates. |
| `QualityReport` | Immutable Value Object containing numerical data quality metrics. |

A POI is identified by its composite OSM identity:
`place_id = f"{osm_type}:{osm_id}"`.

This distinguishes nodes, ways and relations with identical numeric IDs.

`QualityReport.generate()` evaluates completeness, duplicate candidates,
coordinate plausibility, postcode consistency and geographical coverage
using pandas DataFrames without spatial geometries.

`to_dataframe()` formats the numerical metrics as a presentation table.

## 4. Infrastructure Components

| Module | Responsibility |
|---|---|
| `data_preparator.py` | Coordinates technical data preparation and provides a simplified interface to consumers. |
| `prepared_source.py` | Technical DTO containing prepared GeoDataFrames and a QualityReport. |
| `data_loader.py` | Loads local CSV datasets and geographical geometries. |
| `spatial.py` | Performs spatial joins, reprojection and proximity searches. |
| `quality_report_adapter.py` | Converts geographical data into framework-independent inputs for QualityReport. |
| `osm_downloader.py` | Fetches, transforms and persists OSM data. |
| `download_metadata.py` | Reads and writes dataset download dates. |

### Data Preparation Workflow

```mermaid
flowchart TD
    A["Local CSV datasets"] --> B["Data loading"]
    B --> C["Spatial assignment"]
    C --> D["Quality report adapter"]
    D --> E["Domain quality rules"]
    C --> F["PreparedSource"]
    E --> F
```

## 5. Public Interfaces

```python
from config import pdict
from berlin_day_planner.data_preparation.infrastructure.data_preparator import (
    DataPreparator,
)

preparator = DataPreparator(pdict)

# Prepared geographical data for map exploration
prepared = preparator.prepare_source("Culture")

points = prepared.points
plz = prepared.plz
districts = prepared.districts
quality = prepared.quality.to_dataframe()

# Domain objects for day planning
pois = preparator.load_pois("LGBTQ+ places")
```

`load_points()` returns a GeoDataFrame.
`load_pois()` returns a list of POI domain objects.
`prepare_source()` returns a PreparedSource technical DTO.

Records without coordinates are excluded during loading.
Missing POI names become `"Unnamed place"` and missing `kind` values
become empty strings when creating POI objects.

An unknown source label raises a KeyError. Missing dataset files
raise a FileNotFoundError.

### Data Acquisition

```bash
# Download all configured sources
python download_osm.py

# Download a specific source
python download_osm.py "Bars & nightlife"
```

These commands perform external API requests and update local CSV
datasets and download metadata.

## 6. Design Decisions

- **Separation of Concerns:** Loading, geographical processing,
  quality evaluation and persistence have independent responsibilities.
- **Dependency Direction:** Infrastructure depends on Domain.
  Domain does not depend on external frameworks.
- **Adapter:** The quality report adapter translates GeoPandas data
  into inputs accepted by domain rules.
- **Facade-like Interface:** DataPreparator provides a simplified
  entry point for data consumers.
- **Configuration Injection:** Dataset paths, geographical boundaries,
  CRS settings and quality thresholds are supplied explicitly.
- **Minimal Abstraction:** Technical operations remain functions
  where classes or additional protocols are unnecessary.
- **Spatial Consistency:** Spatial joins use the within predicate.
  Metric distance calculations use EPSG:25833.
- **Interface Separation:** Streamlit caching and presentation remain
  outside the bounded context.

## 7. Data Sources and Quality

The downloader preserves available `lgbtq`, `gay` and `lgbtq:*` tags
across all OSM sources. General data sources are not filtered by LGBTQ+
metadata. Tag interpretation belongs to downstream domain rules.

CSV datasets use semicolon separators, UTF-8 encoding and LF line endings.

Dataset snapshot (2026-12-18):

| Metric | Value |
|---|---:|
| OSM data sources | 10 |
| Total POI records | 22,855 |
| Records with LGBTQ+ metadata | 215 |
| Bars, pubs and nightclubs | 2,012 |

Counts are aggregated across sources and do not represent unique POIs.
Metadata presence does not necessarily indicate a positive LGBTQ+
classification.

## 8. Testing

| Test category | Scope |
|---|---|
| Domain unit tests | POI identity, immutability and quality rules. |
| Infrastructure integration tests | Spatial operations, adapters, loading, preparation, transformation and persistence. |
| Architecture tests | Allowed imports and dependency directions, checked using AST. |

Tests use controlled fixtures, temporary files and mocked OSMnx responses.
External API requests are not required.

```bash
# Domain tests
python -m pytest tests/data_preparation/domain/ -v

# Infrastructure tests
python -m pytest tests/data_preparation/infrastructure/ -v

# Architecture tests
python -m pytest tests/test_architecture.py -v

# Complete test suite
python -m pytest -q
```

Verified project test results: **106 passed**, including two architecture
tests scoped to Data Preparation.

## 9. Integration and Limitations

Map Exploration consumes prepared geographical data and quality reports.
Day Planning can consume POI domain objects. Streamlit-facing functions
handle caching and conversion to presentation formats.

Known limitations:

- POIs contain core attributes without runtime type validation.
- Deduplication across sources belongs to downstream consumers.
- Spatial assignment excludes polygon boundaries and retains the first
  match when geographical areas overlap.
- External API failures and empty responses are not comprehensively handled.
- The downloader requires a supported category column when deriving kind.

### Related Documentation

- [Shared class diagram](../../docs/diagrams/class_uml_v2.md)
- [Shared glossary](../../docs/glossary.md)
- [Context map](../../docs/context_map.md)
- [Architecture documentation](../../docs/architecture.md)

Developer: Michael Schön · Reviewer: Joana Wardenga
