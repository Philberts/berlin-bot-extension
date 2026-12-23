"""
Only for demonstration purposes to check if the DayPlan functionalities are correctly
shown in berlin_day_planner/day_planning/presentation/streamlit_view.py
Run with 
streamlit run demo_day_planner.py
"""

import geopandas as gpd
import streamlit as st
from shapely.geometry import Point
from types import SimpleNamespace

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.infrastructure.straight_line_estimator import (
    StraightLineEstimator,
)
from berlin_day_planner.day_planning.presentation.streamlit_view import (
    get_session_day_plan,
    render_day_planner,
)

pois = [
    POI("node", "1", "Museum Island", "museum", 52.5169, 13.4019),
    POI("node", "2", "Pergamon Museum", "museum", 52.5212, 13.3969),
    POI("node", "3", "SchwuZ", "club", 52.4812, 13.4310),
    POI("node", "4", "Schwules Museum", "museum", 52.5003, 13.3640),
    POI("node", "5", "Brandenburg Gate", "monument", 52.5163, 13.3777),
    POI("node", "6", "Berliner Dom", "church", 52.5191, 13.4010),
]
selection = SimpleNamespace(
    pois=gpd.GeoDataFrame(
        {
            "place_id": [p.place_id for p in pois],  # same format as the domain
            "osm_type": [p.osm_type for p in pois],
            "osm_id": [p.osm_id for p in pois],
            "name": [p.name for p in pois],
            "kind": [p.kind for p in pois],
            "lat": [p.lat for p in pois],
            "lon": [p.lon for p in pois],
        },
        geometry=[Point(p.lon, p.lat) for p in pois],
        crs="EPSG:4326",
    )
)

table = render_day_planner(
    get_session_day_plan(),
    selection,
    travel_estimator=StraightLineEstimator(),
)
st.dataframe(table)  # what the chat assistant would receive
