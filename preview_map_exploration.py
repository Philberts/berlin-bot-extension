"""Preview of the new map_exploration page, before it is wired into main.py.

Run:  streamlit run preview_map_exploration.py

!!!! Temporary dev script: delete it once render_map_exploration is wired into the app (see
berlin_day_planner/map_exploration/README.md, "TODO after the merge").
"""

import os

# same as main.py: relative "datasets/" paths work from any working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from config import pdict

from berlin_day_planner.map_exploration.presentation.streamlit_view import (
    render_map_exploration,
)

from core.methods import prepare_source
from berlin_day_planner.data_preparation.infrastructure.download_metadata import download_date


st.set_page_config(page_title="Map exploration (preview)", layout="wide")
st.title("Map exploration (preview)")

result = render_map_exploration(pdict, prepare_source, download_date)

# what the chat assistant would receive
if result is not None:
    with st.expander("Debug: ExplorationResult"):
        st.write(result.selection)
        st.write("POIs:", len(result.pois), " · areas without POIs:", result.indicator.areas_without_pois())
        st.dataframe(result.indicator.ranking(), hide_index=True)
