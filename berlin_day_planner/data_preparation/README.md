# Data Preparation

## Responsibility

The Data Preparation bounded context downloads OpenStreetMap (OSM) data once, checks its quality and delivers prepared POIs to the other bounded contexts.

## Scope

- Load OSM points from local CSV datasets.
- Load postal code (PLZ) and district (Bezirk) geometries.
- Assign geographical areas to POIs through spatial joins.
- Generate data quality reports.
- Provide prepared POIs to Map Exploration and Day Planning.
- Maintain OSM data acquisition and download metadata.

## Planned Classes

| Class | Responsibility |
|---|---|
| `DataPreparator` | Coordinate data loading and preparation. |
| `POI` | Represent an individual point of interest. |

The planned classes follow the shared class diagram (`docs/diagrams/class_uml_v2.md`).

The representation of `QualityReport` will be evaluated during the restructuring.

## Design Decisions

- Preserve existing behaviour during refactoring.
- Separate data preparation from Streamlit-specific functionality.
- Keep GeoPandas for geographical operations.
- Preserve geographical area assignments for data quality checks and downstream contexts.
- Separate refactoring from functional simplifications.
- Introduce design patterns only when they address a concrete problem.

## Testing Strategy

Characterization tests will be written before restructuring existing functionality. New functionality will follow the Red-Green-Refactor cycle.

Tests will use small, controlled datasets whenever possible, avoiding external API calls and dependencies on production datasets.

## Open Decisions

- Ownership and shared interface of the `POI` class.
- Representation of the unique OSM object identifier.
- Representation of `QualityReport`.
- Removal of population-related code following the agreed indicator simplification.
- Final map types supported by Map Exploration.

## Development

- Developer: Michael Schön
- Reviewer: Joana Wardenga
- GitHub Issue: #4
- Branch: `5-restructure-data_preparation`