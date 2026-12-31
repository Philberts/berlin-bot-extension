"""Streamlit UI of map exploration: sidebar menus, key figures, map, POI list.

The only module of this context that imports Streamlit.
Not wired into the app yet, see README.md (TODO after merge).
"""

from collections.abc import Callable, Iterable

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
    MapExplorer,
)
from berlin_day_planner.map_exploration.application.ports import SourceNotAvailableError
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.infrastructure.folium_map import build_map


def render_map_exploration(explorer: MapExplorer, pdict: dict, quality_for: Callable[[str], pd.DataFrame],
    download_date: Callable[[str], str], overlays: Iterable[folium.MacroElement] = (),) -> ExplorationResult | None:
    """Whole map exploration page. Returns the ExplorationResult (for the chat),
    or None if the data of the chosen source has not been downloaded yet.
    explorer, quality_for and download_date are created by the composition root.
    """
    visible = [k for k, v in pdict["sources"].items() if v.get("show", True)]
    source_label = st.sidebar.selectbox("Data source", visible)

    try:
        selection = render_map_selection(pdict, source_label, explorer)
        result = explorer.explore(selection)
    except SourceNotAvailableError:
        st.error(
            "No data for " + source_label + ". Run:  "
            'python download_osm.py "' + source_label + '"'
        )
        return None

    if not result.has_pois:
        st.warning("No places for this selection.")
        return result

    render_results(result, quality_for(source_label), download_date(source_label), overlays)
    return result


def render_map_selection(pdict: dict, source_label: str, explorer: MapExplorer) -> MapSelection:
    """Sidebar menus -> MapSelection."""
    subcat = pdict["sources"][source_label]["subcat"]

    category = st.sidebar.selectbox(
        "Category filter (" + subcat + ")",
        ["All"] + explorer.category_options(source_label, pdict["top_n_category"]),
        key="cat_" + source_label,
    )

    area_label = st.sidebar.selectbox("Area unit", list(pdict["areas"].keys()))

    return MapSelection(
        source_label=source_label,
        area_key=pdict["areas"][area_label],
        category=category,
    )


def render_results(result: ExplorationResult, quality: pd.DataFrame, downloaded: str,
    overlays: Iterable[folium.MacroElement] = (),) -> None:
    """Key figures, map, top areas, POI list with CSV download, quality report."""
    key = result.indicator.area_key
    top = result.indicator.top(3)

    c1, c2, c3 = st.columns(3)
    c1.metric("Places shown", len(result.pois))
    c2.metric(
        "Areas without places",
        "{} of {}".format(result.indicator.areas_without_pois(), len(result.indicator.table)),
    )
    if len(top):
        c3.metric("Most places", "{} ({})".format(top.iloc[0][key], top.iloc[0]["count"]))

    st_folium(build_map(result, overlays), width=1000, height=600, returned_objects=[])
    st.caption("© OpenStreetMap contributors (ODbL) · downloaded: " + downloaded)

    st.write(
        "Top 3 areas: "
        + ", ".join("{} ({})".format(r[key], r["count"]) for _, r in top.iterrows())
    )

    with st.expander("Places ({})".format(len(result.details))):
        st.dataframe(result.details, hide_index=True)
        st.download_button(
            "Download places (CSV)",
            result.details.to_csv(index=False, sep=";").encode("utf-8"),
            file_name="places_{}.csv".format(
                result.selection.source_label.lower().replace(" ", "_")
            ),
            mime="text/csv",
        )

    with st.expander("Data quality"):
        st.dataframe(quality, hide_index=True)
