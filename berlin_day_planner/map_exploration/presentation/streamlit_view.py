"""Streamlit UI of map exploration: sidebar menus, key figures, map, POI list.

The only module of this context that imports Streamlit.
Not wired into the app yet, see README.md (TODO after merge).
"""
from pathlib import Path

import streamlit as st
from streamlit_folium import st_folium

from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.infrastructure.folium_map import build_map


def render_map_exploration(pdict, prepare_source, download_date, overlays=()):
    """Whole map exploration page. Returns the ExplorationResult (for the chat) or None (if the data file of the source is missing).
    prepare_source and download_date come from data_preparation.
    """
    visible = [k for k, v in pdict["sources"].items() if v.get("show", True)]
    source_label = st.sidebar.selectbox("Data source", visible)
    source = pdict["sources"][source_label]
    source_path = Path(pdict["data_dir"]) / source["file"]

    if not source_path.exists():
        st.error(
            "File " + str(source_path) + " not found. Run:  "
            'python download_osm.py "' + source_label + '"'
        )
        return None

    points, plz, districts, quality = prepare_source(source_label, pdict)

    explorer = MapExplorer(points, plz, districts, source["subcat"])
    selection = render_map_selection(pdict, source_label, explorer)
    result = explorer.explore(selection)

    if result.pois.empty:
        st.warning("No places for this selection.")
        return result

    render_results(result, quality, download_date(pdict, source_label), overlays)
    return result


def render_map_selection(pdict, source_label, explorer) -> MapSelection:
    """Sidebar menus -> MapSelection."""
    subcat = pdict["sources"][source_label]["subcat"]

    category = st.sidebar.selectbox(
        "Category filter (" + subcat + ")",
        ["All"] + explorer.category_options(pdict["top_n_category"]),
        key="cat_" + source_label,
    )

    area_label = st.sidebar.selectbox("Area unit", list(pdict["areas"].keys()))

    return MapSelection(
        source_label=source_label,
        area_key=pdict["areas"][area_label],
        category=category,
    )


def render_results(result, quality, downloaded, overlays=()):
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
