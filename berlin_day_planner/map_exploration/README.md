# Map Exploration

Lets the user find places: choose a data source, category and area unit, see the POIs on a point map and the details of each POI (click on a marker).



## Structure

```
map_exploration/
├── domain/                      pure logic (stdlib + pandas only), no GeoPandas, Streamlit, Folium or config import
│   ├── map_selection.py         MapSelection
│   ├── filters.py               category_options(), filter_category()
│   ├── indicator.py             Indicator, calculate_indicator()
│   ├── poi_details.py           poi_details(), pois_in_area()
│   └── lgbtq.py                 is_lgbtq_positive()
├── application/                 imports only the domain (+ stdlib, pandas)
│   ├── ports.py                 PoiRepository (port), UnknownSourceError, SourceNotAvailableError
│   └── map_explorer.py          MapExplorer, ExplorationResult
├── infrastructure/              adapters: GeoPandas, Folium; no Streamlit
│   ├── poi_repository.py        PreparedSourcePoiRepository (real adapter)
│   ├── fake_poi_repository.py   FakePoiRepository (in-memory adapter for tests)
│   └── folium_map.py            build_map()
└── presentation/                interface layer, the only layer that imports Streamlit
    └── streamlit_view.py        render_map_exploration(), render_map_selection(), render_results()
```

| Class | Kind | Glossary term | Responsibility |
|---|---|---|---|
| `MapSelection` | value object | Map Selection | the user's choice: source, area unit, category |
| `Indicator` | value object | Indicator | number of POIs per area, ranking, top areas, empty areas |
| `MapExplorer` | application service | Map Explorer | filter → count → details for the selected data source |
| `ExplorationResult` | value object | Exploration Result | everything the UI and the chat need for one selection |
| `PoiRepository` | port (Protocol) | – | what `MapExplorer` needs from outside: POIs and areas |
| `PreparedSourcePoiRepository` | adapter | – | implements the port on top of data_preparation |
| `FakePoiRepository` | adapter (fake) | – | implements the port with hand-made data |

```mermaid
classDiagram
    class MapSelection {
        +source_label : str
        +area_key : str
        +category : str
    }
    class MapExplorer {
        +category_options(source_label, n) list~str~
        +explore(selection) ExplorationResult
    }
    class ExplorationResult {
        +selection : MapSelection
        +pois : DataFrame
        +indicator : Indicator
        +details : DataFrame
        +has_pois : bool
    }
    class Indicator {
        +area_key : str
        +ranking() DataFrame
        +top(n) DataFrame
        +areas_without_pois() int
    }
    class PoiRepository {
        <<Protocol>>
        +get_pois(source_label) DataFrame
        +get_areas(area_key) DataFrame
    }
    MapExplorer ..> ExplorationResult : creates
    MapExplorer --> PoiRepository : uses
    PreparedSourcePoiRepository ..|> PoiRepository
    FakePoiRepository ..|> PoiRepository
    ExplorationResult *-- MapSelection
    ExplorationResult *-- Indicator
```

## Domain layer (Step 2)

- **Domain types:** `MapSelection`, `Indicator` (frozen dataclasses).
- **Pure functions:** `calculate_indicator()` (POIs per area, empty areas count as 0), `filter_category()`, `poi_details()`, `is_lgbtq_positive()`.
- **Domain objects are plain pandas DataFrames without geometry** (POIs with `lat`/`lon`, `PLZ`, `Bezirk`); the adapter converts the GeoDataFrames.


### Domain rules

Invalid selections raise a `ValueError` when the `MapSelection` is created (e.g. an unknown area unit); an empty selection is not an error but returns a result with no POIs.

## Application layer (Step 3)

| Role | Name in code |
|---|---|
| Use case | `MapExplorer.explore(selection)` |
| Request object | `MapSelection` |
| Result object | `ExplorationResult` |
| Port | `PoiRepository` |

- `explore(selection)` is this context's `execute(request)`; `MapSelection` is a domain value object used as the request.
- `MapExplorer` gets the port in its constructor (dependency inversion) and never creates it.
- **Unknown source** → `UnknownSourceError`; **source without data** (not downloaded) → `SourceNotAvailableError`; **no POIs match** → no error, `result.has_pois` is `False`.
- `ExplorationResult` contains no GeoDataFrame, no map and no UI text. The use case adds the column `lgbtq_positive`, so the map only reads it.
- Quality notes are not part of the result: the quality report belongs to data_preparation and is passed to the page separately.

## Infrastructure layer (Step 4)

| Adapter | Implements | What it does |
|---|---|---|
| `PreparedSourcePoiRepository` | `PoiRepository` | delegates loading and the spatial join to data_preparation (functions passed in), drops `geometry` and returns plain DataFrames; raises the named errors |
| `FakePoiRepository` | `PoiRepository` | the same port with hand-made data (`sample_pois()`, `sample_areas()`), for tests and development without data files |
| `build_map()` | – | draws an `ExplorationResult` as a Folium point map; computes nothing |



## Presentation layer (= Interface)

- `streamlit_view.py` reads the widgets, builds a `MapSelection`, calls `explorer.explore(selection)` and shows the result. No filtering, counting or file access.
- It catches `SourceNotAvailableError` and shows the `download_osm.py` hint.
- **Composition root:** for now `preview_map_exploration.py` creates the adapter and `MapExplorer` and passes them to the page; after the merge this moves to `main.py`.

## Glossary
New terms of this context:

| Term | Meaning | Name in code |
|---|---|---|
| Area Unit | The kind of area POIs are counted in: postal code (PLZ) or district (Bezirk). | `MapSelection.area_key` |
| Ranking | The areas with at least one POI, the area with the most POIs first. | `Indicator.ranking()`, `Indicator.top()` |
| POI Details | The information about a single POI shown to the user: name, category, area, opening hours, wheelchair access, LGBTQ+ tag. | `poi_details()` |
| Popup | The box with the POI Details that opens when the user clicks a POI on the map. | `build_map()` |
| LGBTQ+ Positive | A POI with at least one LGBTQ+ tag in OSM that is not "no" (e.g. primary, welcome, friendly). Shown as a rainbow heart, all other POIs as a purple heart. | `is_lgbtq_positive()`, column `lgbtq_positive` |
| Exploration Result | Everything the current Map Selection produces: the filtered POIs, the Indicator and the POI Details. | `ExplorationResult` |
| Map Explorer | Applies a Map Selection to the POIs of one DataSource. | `MapExplorer` |
| Overlay | An extra layer drawn on top of the map by another context, e.g. a Route from day_planning. | `build_map(overlays=...)` |

## Interfaces

| Direction | What |
|---|---|
| data_preparation → here | `DataPreparator.prepare_source(label)` → `PreparedSource` (points with `PLZ`, `Bezirk`; quality report) and `load_areas(...)`. The composition root **passes them in** to `PreparedSourcePoiRepository`, so this context does not import data_preparation. `download_date` and the quality report are passed to the page. |
| here → chat_assistant | `ExplorationResult` (contains the `MapSelection`) |
| here → day_planning | `ExplorationResult.pois`: plain DataFrame with `lat`/`lon`, **no geometry** |
| day_planning → here | route layers via `build_map(result, overlays=[...])` |

## Usage

```python
repository = PreparedSourcePoiRepository(prepare_source, load_area, pdict["sources"], pdict["data_dir"])
explorer = MapExplorer(repository, {label: cfg["subcat"] for label, cfg in pdict["sources"].items()})

result = render_map_exploration(explorer, pdict, quality_for, download_date)
```

Full example: `preview_map_exploration.py` (`streamlit run preview_map_exploration.py`).

## Tests

```bash
pytest tests/map_exploration
```

| Layer | Tests |
|---|---|
| Domain | `tests/map_exploration/domain/`: unit tests, no setup |
| Application | `tests/map_exploration/application/`: `MapExplorer` with `FakePoiRepository`: success, unknown source, source without data, no POIs match |
| Infrastructure | `tests/map_exploration/infrastructure/`: `build_map`, and an integration test of the real adapter on the fixture files in `tests/data/map_exploration/` (returns plain DataFrames with the same columns as the fake) |
| Architecture | not yet: shared `tests/test_architecture.py` for all contexts (see TODO) |

## Possible improvements & noticed inconsistencies

- **Category icons:** a different icon per category (e.g. glass for bars, film for cinemas). LGBTQ+ positive POIs could keep the rainbow
  colour with the category icon on top.
-  **Sources left over from the original exercise:** Pharmacies, Supermarkets, Fast food (and the hidden
      Playgrounds, Charging stations) do not fit a queer day planner. Decide as a team which sources the app keeps.

## TODO after the merge

The old code in `core/methods.py` includes residents and three indicators. The new
context only counts POIs. After all four contexts are merged:

- [ ] **Wire in:** move the composition root from `preview_map_exploration.py` to `main.py` and replace the map part of
      `make_streamlit_app` (`core/methods.py`) with `render_map_exploration(...)`; then delete `preview_map_exploration.py`
- [ ] **core/methods.py:** delete `preprop_resid`, `residents_by_area`, `aggregate`, `make_map` and the
      old menu, map and table code
- [ ] **main.py:** remove reading `plz_einwohner.csv` and the `df_residents` argument
- [ ] **config.py:** remove `file_residents`, `indicators`, `min_residents`, `maptypes`, `colorscales`
      (only the point map is used)
- [ ] **datasets/:** delete `plz_einwohner.csv` if nothing else uses it
- [ ] **core/chat.py**  `build_context` reads `agg` columns `Einwohner`,
      `area_km2`, `value` and the indicator `ind`, which no longer exist. New input: `ExplorationResult` + quality.
- [ ] **day_planning:** `get_nearest_neighbors` expects `ExplorationResult.pois` as a GeoDataFrame; it is now a plain
      DataFrame with `lat`/`lon`
- [x] **use PreparedSource** directly instead of the tuple from core.methods.prepare_source (done in the preview)
- [ ] **Docs:** add new classes to the class diagram and the new terms to glossary
- [ ] **Architecture test:** `tests/test_architecture.py` (ast) must also check `map_exploration/domain/` and `map_exploration/application/`
- [ ] **Sequence diagram:** update it with exactly page (`render_map_exploration`), use case (`MapExplorer.explore`), port (`PoiRepository`), domain function (`calculate_indicator`)
