# DayPlan Documentation

This document describes the refactoring of the day planning logic into the
`berlin_day_planner/day_planning` bounded context.

## DayPlan Domain Object

`DayPlan` represents an ordered list of POI stops for a planned day.

The implementation is in
`berlin_day_planner/day_planning/domain/day_plan.py`.

### Attributes

- `stops`: The ordered list of POI objects. Duplicate POIs are permitted.

### Stop Management

- `add(poi)`: Appends a POI to the end of `stops`. It rejects values that are
  not POI instances. Duplicate POIs are allowed.
- `remove(index)`: Removes the POI at the supplied list position. Negative
  indices and indices outside the list are rejected.
- `clear_plan()`: Removes every stop from the plan.
- `reorder(poi, target_pos)`: Moves the first matching POI to a valid,
  zero-based target position. The POI must be present in `stops`, and the
  target position must already exist in the list.

The stop-management methods are covered by tests in
`tests/day_planning/domain/test_day_plan.py`.

## Nearest Neighbour Search

`get_nearest_neighbors(poi, current_poi_selection, n_neighbors=None)` searches
the POIs in the current `ExplorationResult` relative to a known origin POI.

The candidates:

- must contain the origin POI;
- exclude the origin itself;
- are projected from EPSG:4326 to EPSG:25833 for metric distance calculations;
- are sorted by straight-line distance in metres, then by `place_id`;
- are converted back into POI domain objects.

A requested neighbour count can override `n_neighbors` for a single call.
If the selection contains fewer POIs than requested, it returns all available
candidate POIs. Invalid neighbour counts and unknown origin POIs raise
`ValueError` or `TypeError` as appropriate.

This calculation is a straight-line estimate, not a walking or public
transport route.

## Distance Calculation

`distance_between_pois(from_poi, to_poi)` transforms both POI coordinates to
EPSG:25833 and returns the straight-line Euclidean distance in metres. It is
defined in `berlin_day_planner/day_planning/domain/distance.py`, independently
of `DayPlan`.

Both arguments must be POI instances. The result is rounded in
`day_plan_table()` but remains unrounded here.

## Table Representation

`day_plan_table()` returns a pandas DataFrame for presentation and chat
assistant use. It contains:

- `stop`: One-based stop number.
- `name`: POI name.
- `kind`: POI category.
- `lat`: Latitude.
- `lon`: Longitude.
- `distance_from_previous_m`: Rounded straight-line distance from the previous
  stop. The first stop has a missing value.

The table is refreshed from the current `stops` list after additions, removals,
reordering and clearing.

## Exporting Day Plans

Exporting uses the Strategy pattern to keep format selection separate from
the file-format implementations:

- `CsvExporter`, `ExcelExporter` and `PdfExporter` are interchangeable
  strategies implementing the `DayPlanExporter` protocol. Each converts
  prepared `StopRow` values into bytes for its format.
- `_build_export_day_plan()` in
  `berlin_day_planner/day_planning/presentation/streamlit_view.py` is a simple
  factory function: it creates an `ExportDayPlan` use case and registers one
  exporter for each `ExportFormat`. The insertion order puts PDF first in the UI.
  `berlin_day_planner/day_planning/presentation/streamlit_view.py` acts as the
  factory: it creates an `ExportDayPlan` use case and registers one exporter
  for each `ExportFormat`. The insertion order puts PDF first in the UI.
- `ExportDayPlan.execute(plan, format)` builds the export rows, selects the
  registered exporter, and returns an `ExportedFile` containing the bytes,
  filename and media type. It rejects empty plans and unregistered formats.
- The Streamlit view lets the user choose a format and downloads the returned
  file. A caller can inject an `ExportDayPlan`; otherwise the view builds one
  using the factory.

The implementations live in
`berlin_day_planner/day_planning/infrastructure/exporters.py`; the protocol,
format enum and use case are in
`berlin_day_planner/day_planning/application/ports.py`. Export behavior and
the Streamlit download wiring are covered by tests under
`tests/day_planning/infrastructure/` and
`tests/day_planning/presentation/`.

## Not Yet Implemented

Route objects and walking-route calculation are not implemented in the day
planning domain yet.

## Class Diagram Changes

The class diagram should reflect the implemented API:

- `DayPlan` stores `stops: list[POI]`.
- `DayPlan` no longer holds n_neighbors to control default neighbour count,
it is even now user configurable.
- `DayPlan` provides `add()`, `remove()`, `clear_plan()`, `reorder()`,
- 'DayPlan' no longer provides `get_nearest_neighbors()`, since it doesn't use the class at all.
- The standalone `distance_between_pois()` function is defined in the
  day-planning domain's `distance.py` module and NO LONGER in DayPlan.
- The presentation function `day_plan_table()` creates a table from a `DayPlan`.
- `POI` exposes `osm_type`, `osm_id`, `name`, `kind`, `lat`, `lon` and
  `place_id`.
