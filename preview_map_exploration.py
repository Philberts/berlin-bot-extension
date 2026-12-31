"""Preview of the new map_exploration page, before it is wired into main.py.

Run:  streamlit run preview_map_exploration.py

This script is a temporary composition root: it creates the adapter and the use case and hands them
to the page, as main.py will do after the merge.

!!!! Temporary dev script: delete it once render_map_exploration is wired into the app (see
berlin_day_planner/map_exploration/README.md, "TODO after the merge").
"""

import os

# same as main.py: relative "datasets/" paths work from any working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from config import pdict

from berlin_day_planner.data_preparation.application.data_preparator import DataPreparator
from berlin_day_planner.data_preparation.infrastructure.data_loader import load_areas
from berlin_day_planner.data_preparation.infrastructure.download_metadata import download_date
from berlin_day_planner.map_exploration.application.map_explorer import MapExplorer
from berlin_day_planner.map_exploration.infrastructure.poi_repository import (
    PreparedSourcePoiRepository,
)
from berlin_day_planner.map_exploration.presentation.streamlit_view import (
    render_map_exploration,
)


# ---- cached data_preparation functions (caching belongs to the interface) ----

@st.cache_data(show_spinner="Loading data and assigning areas ...")
def prepare_source(source_label):
    """PreparedSource of one data source (points with PLZ/Bezirk, areas, quality report)."""
    return DataPreparator(pdict).prepare_source(source_label)


@st.cache_data
def load_area(area_key):
    """Area polygons of one area unit ("PLZ" or "Bezirk")."""
    file = {"PLZ": pdict["file_plz"], "Bezirk": pdict["file_dis"]}[area_key]
    return load_areas(file, area_key, data_dir=pdict["data_dir"], crs_geo=pdict["crs_geo"])


# ---- composition root: adapter -> use case -> page --------------------------

repository = PreparedSourcePoiRepository(
    prepare_source=prepare_source,
    load_areas=load_area,
    sources=pdict["sources"],
    data_dir=pdict["data_dir"],
)
explorer = MapExplorer(
    repository,
    {label: cfg["subcat"] for label, cfg in pdict["sources"].items()},
)

st.set_page_config(page_title="Map exploration (preview)", layout="wide")
st.title("Map exploration (preview)")

result = render_map_exploration(
    explorer,
    pdict,
    quality_for=lambda label: prepare_source(label).quality.to_dataframe(),
    download_date=lambda label: download_date(pdict, label),
)

# what the chat assistant would receive
if result is not None:
    with st.expander("Debug: ExplorationResult"):
        st.write(result.selection)
        st.write("POIs:", len(result.pois), " · areas without POIs:", result.indicator.areas_without_pois())
        st.dataframe(result.indicator.ranking(), hide_index=True)
