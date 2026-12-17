# Map Exploration

Lets the user find places: choose a data source, category and area unit, see the POIs on a point map and the details of each POI (click on a marker).



## Structure

```
map_exploration/
├── domain/                  pure logic (pandas/geopandas), no Streamlit, Folium or config import
│   ├── map_selection.py     MapSelection
│   ├── filters.py           category_options(), filter_category()
│   ├── indicator.py         Indicator, calculate_indicator()
│   ├── poi_details.py       poi_details(), pois_in_area()
│   └── lgbtq.py             is_lgbtq_positive()
├── application/
│   └── map_explorer.py      MapExplorer, ExplorationResult
└── presentation/            the only layer that imports Streamlit / Folium
    ├── folium_map.py        build_map()
    └── streamlit_view.py    render_map_exploration(), render_map_selection(), render_results()
```

| Class | Kind | Glossary term | Responsibility |
|---|---|---|---|
| `MapSelection` | value object | Map Selection | the user's choice: source, area unit, category |
| `Indicator` | value object | Indicator | number of POIs per area, ranking, top areas, empty areas |
| `MapExplorer` | application service | Map Explorer | filter → count → details for one data source |
| `ExplorationResult` | value object | Exploration Result | everything the UI and the chat need for one selection |

```mermaid
classDiagram
    class MapSelection {
        +source_label : str
        +area_key : str
        +category : str
    }
    class MapExplorer {
        +category_options(n) list~str~
        +explore(selection) ExplorationResult
    }
    class ExplorationResult {
        +selection : MapSelection
        +pois : GeoDataFrame
        +indicator : Indicator
        +details : DataFrame
    }
    class Indicator {
        +area_key : str
        +ranking() DataFrame
        +top(n) DataFrame
        +areas_without_pois() int
    }
    MapExplorer ..> ExplorationResult : creates
    ExplorationResult *-- MapSelection
    ExplorationResult *-- Indicator
```

## Glossary
New terms of this context:

| Term | Meaning | Name in code |
|---|---|---|
| Area Unit | The kind of area POIs are counted in: postal code (PLZ) or district (Bezirk). | `MapSelection.area_key` |
| Ranking | The areas with at least one POI, the area with the most POIs first. | `Indicator.ranking()`, `Indicator.top()` |
| POI Details | The information about a single POI shown to the user: name, category, area, opening hours, wheelchair access, LGBTQ+ tag. | `poi_details()` |
| Popup | The box with the POI Details that opens when the user clicks a POI on the map. | `build_map()` |
| LGBTQ+ Positive | A POI with at least one LGBTQ+ tag in OSM that is not "no" (e.g. primary, welcome, friendly). Shown as a rainbow heart, all other POIs as a purple heart. | `is_lgbtq_positive()` |
| Exploration Result | Everything the current Map Selection produces: the filtered POIs, the Indicator and the POI Details. | `ExplorationResult` |
| Map Explorer | Applies a Map Selection to the POIs of one DataSource. | `MapExplorer` |
| Overlay | An extra layer drawn on top of the map by another context, e.g. a Route from day_planning. | `build_map(overlays=...)` |

## Interfaces

| Direction | What |
|---|---|
| data_preparation → here | `prepare_source(label, pdict)` → points (with `PLZ`, `Bezirk`), plz, districts, quality report; `download_date(pdict, label)`. Both are **passed in** to `render_map_exploration`, so this context does not import data_preparation. |
| here → chat_assistant | `ExplorationResult` (contains the `MapSelection`) + quality report |
| day_planning → here | route layers via `build_map(result, overlays=[...])` |

## Usage

```python
result = render_map_exploration(pdict, prepare_source, download_date)
```

## Tests

```bash
pytest tests/map_exploration
```

## Possible improvements & noticed inconsistencies

- **Category icons:** a different icon per category (e.g. glass for bars, film for cinemas). LGBTQ+ positive POIs could keep the rainbow
  colour with the category icon on top.
- **FOR DATA PREPARATION: Rainbow hearts in every source** RN the downloader drops these tags because they are not in `KEEP` (`osm_downloader.py`). Fix: keep the
  `lgbtq`, `lgbtq:*` and `gay` tags for all sources and download the datasets again. `is_lgbtq_positive()`
  then works for every source without changes here.
-  **No bar / nightlife source:** bars, pubs and nightclubs only exist in the LGBTQ+ source (and only the
      LGBTQ+ tagged ones), while there are general sources for cafes, restaurants and culture. Proposal for
      `config.py`, then `python download_osm.py "Bars & nightlife"`:
      ```python
      "Bars & nightlife": {"tags": {"amenity": ["bar", "pub", "nightclub"]},
                           "file": "osm_bars.csv", "subcat": "kind"},
      ```
-  **Sources left over from the original exercise:** Pharmacies, Supermarkets, Fast food (and the hidden
      Playgrounds, Charging stations) do not fit a queer day planner. Decide as a team which sources the app keeps.

## TODO after the merge

The old code in `core/methods.py` includes residents and three indicators. The new
context only counts POIs. After all four contexts are merged:

- [ ] **Wire in:** replace the map part of `make_streamlit_app` (`core/methods.py`) with `render_map_exploration(...)`
- [ ] **core/methods.py:** delete `preprop_resid`, `residents_by_area`, `aggregate`, `make_map` and the
      old menu, map and table code
- [ ] **main.py:** remove reading `plz_einwohner.csv` and the `df_residents` argument
- [ ] **config.py:** remove `file_residents`, `indicators`, `min_residents`, `maptypes`, `colorscales`
      (only the point map is used)
- [ ] **datasets/:** delete `plz_einwohner.csv` if nothing else uses it
- [ ] **core/chat.py**  `build_context` reads `agg` columns `Einwohner`,
      `area_km2`, `value` and the indicator `ind`, which no longer exist. New input: `ExplorationResult` + quality.
- [ ] **Config injection:** `streamlit_view.py` still uses the `"datasets/"` path. Use the configured data
      directory once data_preparation has it.
- [ ] **Docs:** add `MapSelection`, `Indicator`, `MapExplorer` to the class diagram and the new terms to glossary