
# Data Preparation

## 1. Responsibility

The Data Preparation bounded context is responsible for acquiring,
loading, transforming and checking OpenStreetMap (OSM) data before
making it available to other bounded contexts.

Its main responsibilities are:

- Download OSM data independently of the Streamlit application.
- Transform OSM geographical features into local CSV datasets.
- Load POIs and geographical area geometries.
- Assign postal codes (PLZ) and districts (Bezirk) to POIs.
- Generate data quality reports.
- Provide prepared data to Map Exploration and Day Planning.
- Maintain download metadata.

The Streamlit application does not need to access the OSM API
during normal operation.

## 2. Architecture

The bounded context is organised into three layers following
a pragmatic Domain-Driven Design (DDD) approach.

| Layer | Responsibility |
|---|---|
| Domain | Domain models and geographical processing logic. |
| Application | Coordination of data loading and preparation. |
| Infrastructure | External API access, CSV persistence and metadata management. |

### Package structure

```text
data_preparation/
├── README.md
├── __init__.py
├── application/
│   ├── __init__.py
│   └── data_preparator.py
├── domain/
│   ├── __init__.py
│   ├── poi.py
│   ├── quality_report.py
│   └── spatial.py
└── infrastructure/
    ├── __init__.py
    ├── data_loader.py
    ├── download_metadata.py
    └── osm_downloader.py
```

### Component diagram

```mermaid
flowchart TD
    UI["Streamlit / core.methods"]
    CLI["download_osm.py"]

    subgraph DP["Data Preparation"]
        subgraph APP["Application"]
            PREP["DataPreparator"]
        end

        subgraph DOM["Domain"]
            POI["POI"]
            QR["QualityReport"]
            SP["Spatial assignment"]
        end

        subgraph INF["Infrastructure"]
            DL["Data Loader"]
            OD["OSM Downloader"]
            MD["Download Metadata"]
        end
    end

    CSV[("Local CSV datasets")]
    JSON[("Download metadata JSON")]
    OSM["OpenStreetMap API"]

    UI --> PREP
    UI --> MD
    UI -.->|"Legacy Day Planning access"| DL

    PREP --> POI
    PREP --> QR
    PREP --> SP
    PREP --> DL

    CLI --> OD
    CLI --> MD

    DL --> CSV
    OD --> OSM
    OD --> CSV
    MD --> JSON
```

Streamlit-specific caching remains outside the Data Preparation
package. This allows its components to be used independently
of the user interface.

## 3. Domain Layer

### 3.1 POI

Module: `domain/poi.py`

The `POI` class represents an individual OpenStreetMap point
of interest.

It is implemented as a Python dataclass.

| Attribute | Type | Description |
|---|---|---|
| osm_type | str | OSM element type, such as node, way or relation. |
| osm_id | str | OSM element identifier. |
| name | str | Name of the place. |
| kind | str | Category or type of place. |
| lat | float | Latitude. |
| lon | float | Longitude. |
| place_id | str | Derived composite OSM identifier. |

#### Identity

An OSM identifier alone is not sufficient to uniquely identify
an object because different element types can share the same ID.

The composite identifier is defined as:

```python
place_id = f"{osm_type}:{osm_id}"
```

Examples:

```text
node:12345
way:12345
relation:12345
```

These represent three different OSM objects.

The `place_id` property provides a consistent identifier for
downstream consumers, particularly Day Planning.

The class currently represents a minimal domain model.
Additional attributes can be introduced when required by
other bounded contexts.

### 3.2 QualityReport

Module: `domain/quality_report.py`

The `QualityReport` class encapsulates the generation and
representation of data quality checks.

Public methods:

| Method | Responsibility |
|---|---|
| `generate(gdf_points, gdf_areas, subcat=None)` | Generate a quality report from prepared geographical data. |
| `to_dataframe()` | Convert the report into a pandas DataFrame. |

The report includes the following checks:

- Number of objects.
- Objects without a name.
- Objects without the selected subcategory, when applicable.
- Near-duplicate pairs with the same name.
- Points outside all PLZ areas.
- Implausible geographical coordinates.
- Availability of address postal codes.
- Agreement between address postal codes and spatially assigned PLZ.
- PLZ areas without any object.

Distance thresholds and geographical boundaries are obtained
from the project configuration.

The `generate()` class method provides a named constructor
for creating a report from geographical data.

The `to_dataframe()` method preserves compatibility with
the existing Streamlit presentation.

### 3.3 Spatial Assignment

Module: `domain/spatial.py`

```python
assign_area(gdf_points, gdf_areas, key)
```

Assigns geographical areas to POIs using a spatial left join
with the `within` predicate.

The function:

- Preserves points without a matching geographical area.
- Keeps the first match when multiple polygons contain a point.
- Removes the temporary spatial join index.
- Supports both PLZ and Bezirk assignments.

Points located exactly on a polygon boundary are not considered
inside that polygon by the `within` predicate.

This operation remains a standalone function because it does
not require an independent object or persistent internal state.

## 4. Application Layer

### DataPreparator

Module: `application/data_preparator.py`

The `DataPreparator` class coordinates the data preparation
workflow and provides an entry point for downstream consumers.

The project configuration is passed through its constructor.

```python
from config import pdict

from berlin_day_planner.data_preparation.application.data_preparator import (
    DataPreparator,
)

preparator = DataPreparator(pdict)
```

### Public interface

| Method | Return value |
|---|---|
| `load_points(source_label)` | GeoDataFrame containing the source POIs. |
| `load_pois(source_label)` | List of POI domain objects. |
| `prepare_source(source_label)` | Tuple containing prepared points, PLZ geometries, district geometries and a quality report DataFrame. |

### Data preparation workflow

```mermaid
flowchart TD
    A["prepare_source(source_label)"]
    B["Load PLZ geometries"]
    C["Load district geometries"]
    D["Load OSM points"]
    E["Assign PLZ"]
    F["Assign Bezirk"]
    G["Generate QualityReport"]
    H["Convert report to DataFrame"]
    I["Return prepared datasets"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

The existing return structure of `prepare_source()` has been
preserved to avoid breaking the Streamlit application.

### Example: Map Exploration

```python
points, plz, districts, quality = preparator.prepare_source(
    "Culture"
)
```

The returned objects can be used for map visualisation,
category filtering and data quality reporting.

### Example: Day Planning

```python
pois = preparator.load_pois("LGBTQ+ places")

for poi in pois:
    print(poi.place_id, poi.name)
```

The `load_pois()` method converts geographical records into
POI domain objects.

Missing names are represented as `"Unnamed place"`.
Missing categories are represented as empty strings.

This method provides a domain-oriented interface without
replacing the existing GeoDataFrame-based interfaces.

Deduplication across multiple data sources is not performed
by this method.

## 5. Infrastructure Layer

### 5.1 Data Loader

Module: `infrastructure/data_loader.py`

| Function | Responsibility |
|---|---|
| `load_osm_points(file)` | Load OSM CSV data into a GeoDataFrame. |
| `load_areas(file, key)` | Load and dissolve geographical polygons by area identifier. |

The loader preserves the existing geographical processing
behaviour, including:

- Semicolon-separated CSV input.
- Removal of POIs with missing coordinates.
- Preservation of leading zeros in address postal codes.
- Conversion of longitude and latitude into point geometries.
- Conversion of WKT geometries into geographical polygons.
- Dissolution of polygons sharing the same area identifier.

### 5.2 OSM Downloader

Module: `infrastructure/osm_downloader.py`

The OSM downloading workflow has been separated into
independent operations.

| Function | Responsibility |
|---|---|
| `fetch_osm_features(cfg)` | Retrieve geographical features through OSMnx. |
| `transform_osm_features(gdf, cfg)` | Transform OSM features into a clean tabular dataset. |
| `save_osm_features(df, cfg)` | Persist transformed data as a local CSV file. |
| `download_source(label, cfg)` | Coordinate fetching, transformation and persistence. |

The transformation preserves the original behaviour:

- Extraction of OSM element types and identifiers.
- Filtering of negative or missing LGBTQ+ tags when configured.
- Derivation of the `kind` attribute.
- Conversion of geographical features into representative points.
- Addition of missing output columns.
- Deduplication using OSM type and identifier.

The original `download_osm.py` script remains the command-line
entry point.

```bash
# Download all configured sources
python download_osm.py

# Download a single source
python download_osm.py Culture
```

These commands perform real external API requests and update
local datasets.

### 5.3 Download Metadata

Module: `infrastructure/download_metadata.py`

| Function | Responsibility |
|---|---|
| `write_info(config, label)` | Store the download date of a source. |
| `download_date(config, label)` | Retrieve the recorded download date. |

Download dates are stored in the configured JSON file.

When no date is available for a source, the reader returns
`"unknown"`.

The metadata is shared between the download script and
the Streamlit application.

## 6. Class Diagram

The following diagram represents the classes implemented
within the Data Preparation bounded context.

```mermaid
classDiagram
    direction TB

    class DataPreparator {
        -dict _config
        +load_points(source_label) GeoDataFrame
        +load_pois(source_label) list~POI~
        +prepare_source(source_label) tuple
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

    class QualityReport {
        -list _rows
        +generate(gdf_points, gdf_areas, subcat)$ QualityReport
        +to_dataframe() DataFrame
    }

    DataPreparator ..> POI : creates
    DataPreparator ..> QualityReport : generates
```

The diagram extends the shared project class diagram with
the implemented `QualityReport` class and the composite
OSM identity of `POI`.

Infrastructure operations and spatial assignment remain
functions rather than additional classes.

## 7. Design Decisions

### Separation of Concerns

Data loading, geographical processing, quality reporting,
external API access and persistence have been separated
into dedicated modules.

### Single Responsibility Principle

Classes and functions have been assigned focused
responsibilities.

For example, the OSM downloader separates fetching,
transformation and persistence.

### Configuration Injection

The `DataPreparator` receives its configuration through
its constructor instead of obtaining the complete
configuration internally.

Some lower-level geographical operations still use
the shared project configuration.

### Facade-like Application Interface

`DataPreparator` provides a simplified interface to
multiple data preparation operations.

Consumers do not need to coordinate data loading,
spatial assignment and quality reporting individually.

### Named Constructor

`QualityReport.generate()` creates a report from
geographical data through a class method.

### Extract Function and Extract Class

Existing functionality has been progressively extracted
from `core/methods.py` and `download_osm.py` into dedicated
functions, classes and modules.

### Backward Compatibility

Existing application interfaces and return structures
have been preserved wherever possible.

Temporary compatibility functions remain where required
by the current Streamlit application or other bounded
contexts.

### Avoiding Unnecessary Abstraction

Standalone functions are retained when no object state
or independent lifecycle is required.

Design patterns have been considered, but additional
abstractions have not been introduced without a concrete
design problem.

## 8. Testing Strategy

Existing functionality was protected using characterization
tests before refactoring.

New functionality, particularly the POI domain model and
its integration into DataPreparator, was developed using
the Red-Green-Refactor approach.

The tests use:

- pytest fixtures.
- Small, controlled geographical datasets.
- Temporary directories and CSV files.
- Monkeypatching of external dependencies.
- Mocked OSMnx responses.
- Approximate comparisons for geographical coordinates.
- DataFrame equality assertions.

No real OSM API requests are required to execute the
automated test suite.

### Test structure

```text
tests/data_preparation/
├── application/
│   └── test_data_preparator.py
├── domain/
│   ├── test_poi.py
│   ├── test_quality_report.py
│   └── test_spatial.py
└── infrastructure/
    ├── test_data_loader.py
    ├── test_download_metadata.py
    └── test_osm_downloader.py
```

### Test distribution by component

| Component | Number of tests |
|---|---:|
| DataPreparator | 17 |
| POI | 4 |
| QualityReport | 10 |
| Spatial assignment | 5 |
| Data Loader | 8 |
| Download Metadata | 7 |
| OSM Downloader | 11 |
| **Data Preparation total** | **62** |
| Existing Map Exploration tests | 8 |
| **Project total** | **70** |

### Running the tests

From the repository root:

```bash
# Install development dependencies
python -m pip install -r requirements-dev.txt

# Run Data Preparation tests
python -m pytest tests/data_preparation/ -v

# Run the complete project test suite
python -m pytest -q
```

The latest confirmed full test run reported:

```text
70 passed
```

These results refer to the Data Preparation development
branch before integration with the other development branches.

## 9. Proposed Glossary Updates

The following additions and refinements are proposed
for the shared project glossary.

| Term | Definition | Code representation |
|---|---|---|
| POI | An OSM place with a composite identity, name, category and coordinates. | `POI` |
| OSM Identity | The combination of OSM element type and identifier. | `POI.place_id` |
| Data Preparator | Application component coordinating data loading, geographical assignment and quality reporting. | `DataPreparator` |
| Quality Report | Structured results of data quality checks performed on geographical data. | `QualityReport` |
| Spatial Assignment | Association of a POI with a geographical area through a spatial join. | `assign_area()` |
| Download Metadata | Information about when a data source was downloaded. | `write_info()`, `download_date()` |
| OSM Downloader | Infrastructure component responsible for acquiring, transforming and storing OSM data. | `download_source()` |

The existing DataSource glossary term is retained.

A separate `DataSource` class has not been introduced,
in accordance with the selected shared class diagram.

## 10. Known Limitations and Future Work

- The POI domain model currently contains only the core
  attributes required by the shared class diagram.
- The POI dataclass does not enforce runtime type validation
  or immutable identity attributes.
- The integration of POI objects into all downstream
  consumers remains to be completed.
- The `kind` attribute may be empty for sources without
  that column.
- The downloader assumes that at least one supported
  category column exists when deriving `kind`.
- External API failures and empty API responses are not
  comprehensively covered by the current tests.
- Automated downloader tests use mocked responses rather
  than live OSM requests.
- Some lower-level operations still depend on the shared
  project configuration.
- The current spatial assignment keeps the first match
  when geographical polygons overlap.
- The compatibility wrapper for loading OSM points remains
  until Day Planning completes its restructuring.
- Streamlit caching is preserved at the application
  integration boundary, but internal caching behaviour
  is not identical to the original implementation.
- Population-related processing and map simplifications
  require coordination with Map Exploration.
- The shared class diagram and glossary will be consolidated
  after the other bounded contexts complete their
  restructuring.

## 11. Development

- Developer: Michael Schön
- Reviewer: Joana Wardenga
- GitHub Issue: #4
- Branch: `5-restructure-data_preparation`

### Related project documentation

- [Shared class diagram](../../docs/diagrams/class_uml_v2.md)
- [Shared glossary](../../docs/glossary.md)
- [Context map](../../docs/context_map.md)
- [Architecture documentation](../../docs/architecture.md)
