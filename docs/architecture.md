# Initial DDD Architecture

## 1. Objective

Introduce an initial Domain-Driven Design (DDD) structure into the existing Berlin Bot repository without changing the application's functionality.

The refactoring follows an incremental approach, separating selected domain logic from the existing application module while preserving backward compatibility.

## 2. Bounded Contexts

Based on the Event Storming exercise and the team's Context Map, four initial bounded contexts have been defined:

- **Data Preparation:** OSM data acquisition, preparation and quality assessment.
- **Map Exploration:** POI selection, category filtering and geographical analysis.
- **Day Planning:** Selection and management of itinerary stops and distance calculations.
- **Chat Assistant:** User questions, contextual information and LLM interaction.

The context boundaries are aligned with the team's Context Map and may evolve as the application develops.

## 3. Domain Layer

The following functions were extracted from `core/methods.py`:

| Function | Responsibility |
|---|---|
| `filter_category()` | Select POIs matching a given category. |
| `category_options()` | Return the most frequent category values. |
| `_split_values()` | Parse and normalize multi-valued attributes. |

The functions are now located in:

`berlin_day_planner/map_exploration/domain/filters.py`

The original function signatures and behavior have been preserved.

The new domain module does not depend on Streamlit, Folium, external APIs, file access or global application configuration. It operates on pandas-compatible data structures.

## 4. Dependency Structure

Before the refactoring:

```mermaid
flowchart TD
    A[main.py] --> B[core/methods.py]
    T[test_filters.py] --> B
```

After the refactoring:

```mermaid
flowchart TD
    A[main.py] --> B[core/methods.py]
    B --> D[map_exploration/domain/filters.py]
    T[test_filters.py] --> D
```

The existing application imports the extracted functions from the domain module. Unit tests access the domain logic directly without importing the application module.

This improves cohesion, reduces coupling and facilitates independent testing.

## 5. Testing Strategy

Characterization tests were implemented before moving the existing functions to establish a behavioral baseline.

The tests cover:

- Single-category filtering.
- Multi-valued attributes and whitespace.
- Selection of all categories.
- Missing columns.
- Categories without matching records.
- Category extraction and missing values.
- Limiting the number of returned categories.
- Category extraction from missing columns.

## 6. Validation Results

| Validation | Result |
|---|---|
| Unit tests before refactoring | 8/8 passed |
| Backward compatibility after extraction | 8/8 passed |
| Direct domain unit tests | 8/8 passed |
| Streamlit application before refactoring | Passed |
| Streamlit application after refactoring | Passed |

## 7. Future Development

The current implementation establishes a minimal DDD package structure rather than a complete architectural migration.

Future iterations may introduce application and infrastructure layers, migrate additional domain logic, and refine the bounded contexts based on the team's domain model.

Existing functionality should remain operational throughout this incremental process.
