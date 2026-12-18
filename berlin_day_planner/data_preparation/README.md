# Data Preparation

## 1. Scope and Responsibilities

The Data Preparation bounded context acquires, transforms, loads and validates OpenStreetMap (OSM) data for Map Exploration and Day Planning.

Its responsibilities include:

- Downloading OSM features and storing them as local CSV datasets.
- Loading POIs and geographical area geometries.
- Assigning postal codes (PLZ) and districts (Bezirk) to POIs.
- Generating structured data quality reports.
- Providing prepared geographical data and POI domain objects.
- Maintaining download metadata.

Normal Streamlit operation does not require external OSM API requests.

## 2. Architecture

The bounded context follows a pragmatic Domain-Driven Design (DDD) approach.

| Layer | Responsibility |
|---|---|
| Domain | Domain models, spatial assignment and quality metrics. |
| Application | Coordination of data preparation workflows. |
| Infrastructure | External API access, CSV loading, persistence and metadata. |

```text
data_preparation/
├── application/
│   ├── data_preparator.py
│   └── prepared_source.py
├── domain/
│   ├── poi.py
│   ├── quality_report.py
│   └── spatial.py
├── infrastructure/
│   ├── data_loader.py
│   ├── download_metadata.py
│   └── osm_downloader.py
└── README.md
```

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
        +place_id str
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
    DataPreparator ..> QualityReport : generates
    PreparedSource --> QualityReport : contains
```

The diagram shows the main interfaces and selected quality metrics. Infrastructure operations and spatial assignment remain standalone functions.

## 3. Domain Models and Design Decisions

- **POI:** Dataclass representing an OSM place. Its composite identity, `place_id = f"{osm_type}:{osm_id}"`, distinguishes nodes, ways and relations sharing the same numeric identifier.
- **QualityReport:** Immutable Value Object implemented as a frozen dataclass. It stores numerical quality metrics and uses `to_dataframe()` exclusively for presentation formatting.
- **PreparedSource:** Application-layer Data Transfer Object (DTO) containing prepared points, PLZ geometries, district geometries and a QualityReport.
- **Spatial assignment:** Stateless function using a spatial left join with the `within` predicate. Unmatched points are preserved.

Key design decisions:

- **Separation of Concerns and SRP:** Loading, transformation, spatial assignment, quality reporting and persistence have independent responsibilities.
- **Configuration Injection:** Configuration is passed explicitly to application, domain and infrastructure components. Dataset paths and geographical parameters are configurable.
- **Facade-like Interface:** DataPreparator provides a simplified entry point for downstream consumers.
- **Named Constructor:** `QualityReport.generate()` creates a report from geographical data.
- **Backward Compatibility:** Streamlit caching and legacy return-format adapters remain outside the bounded context.
- **Minimal Abstraction:** Stateless operations remain functions rather than unnecessary classes.

## 4. Public Interfaces

### Application

```python
from config import pdict
from berlin_day_planner.data_preparation.application.data_preparator import (
    DataPreparator,
)

preparator = DataPreparator(pdict)

# Map Exploration
prepared = preparator.prepare_source("Culture")
points = prepared.points
plz = prepared.plz
districts = prepared.districts
quality = prepared.quality.to_dataframe()

# Day Planning
pois = preparator.load_pois("LGBTQ+ places")
```

`load_points()` returns a GeoDataFrame, `load_pois()` returns domain objects, and `prepare_source()` returns a PreparedSource DTO after geographical assignment and quality reporting.

Missing POI names become `"Unnamed place"` and missing `kind` values become empty strings.

### Infrastructure

| Module | Public operations |
|---|---|
| `data_loader` | `load_osm_points()`, `load_areas()` |
| `osm_downloader` | `fetch_osm_features()`, `transform_osm_features()`, `save_osm_features()`, `download_source()` |
| `download_metadata` | `write_info()`, `download_date()` |

The downloader separates external API requests, data transformation and CSV persistence.

```bash
# Download all configured sources
python download_osm.py

# Download a specific source
python download_osm.py "Bars & nightlife"
```

These commands perform real API requests and update local datasets and download metadata.

## 5. Data Sources and Quality

The downloader preserves `lgbtq`, `gay` and all available `lgbtq:*` tags across every source, including missing and negative values where records are retained. The interpretation of these tags belongs to downstream consumers.

The dedicated LGBTQ+ source retains its configured filtering behaviour. General sources are not filtered by LGBTQ+ metadata.

CSV files use semicolon separators, UTF-8 encoding and LF line endings.

### Dataset refresh — 2026-12-18

| Metric | Before | After |
|---|---:|---:|
| OSM data sources | 9 | 10 |
| Total POI records | 20,832 | 22,855 |
| Records with LGBTQ+ metadata | 132 | 215 |

The new Bars & nightlife source contains 988 bars, 885 pubs and 139 nightclubs.

All ten datasets passed integrity and preparation checks. No duplicate OSM identities within individual sources or implausible coordinates were found. Ten records could not be assigned to a PLZ area.

Totals are aggregated across sources and do not represent unique POIs. Metadata presence does not necessarily indicate a positive LGBTQ+ classification.

## 6. Testing

Existing behaviour was protected through characterization tests. New functionality was developed using Red-Green-Refactor.

Tests cover domain models, spatial assignment, quality metrics, application workflows, data loading, metadata management and OSM transformation.

Fixtures, temporary files and mocked OSMnx responses allow automated tests to run without external API requests.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/data_preparation/ -v
python -m pytest -q
```

Latest confirmed results on the Data Preparation development branch: **86 Data Preparation tests and 94 project tests passed**.

## 7. Integration and Known Limitations

Map Exploration consumes prepared geographical data and quality reports. Day Planning can consume POI domain objects through DataPreparator.

- The POI model contains core attributes only and does not enforce runtime type validation or immutable identity.
- Deduplication across multiple data sources is the responsibility of downstream consumers.
- Spatial assignment excludes polygon boundaries and retains the first match for overlapping areas.
- External API failures and empty responses are not comprehensively handled.
- The downloader assumes that a supported category column exists when deriving `kind`.
- Legacy compatibility adapters remain until downstream restructuring is completed.

### Proposed Glossary Updates

| Term | Definition |
|---|---|
| OSM Identity | Composite identifier consisting of OSM element type and ID. |
| DataPreparator | Application service coordinating data preparation. |
| PreparedSource | DTO containing prepared geographical data and quality metrics. |
| QualityReport | Immutable Value Object containing numerical quality metrics. |
| Spatial Assignment | Association of POIs with geographical areas. |
| Download Metadata | Recorded download dates for configured data sources. |

### Related Documentation

- [Shared class diagram](../../docs/diagrams/class_uml_v2.md)
- [Shared glossary](../../docs/glossary.md)
- [Context map](../../docs/context_map.md)
- [Architecture documentation](../../docs/architecture.md)

Developer: Michael Schön · Reviewer: Joana Wardenga · Issue: #4
