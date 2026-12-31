"""Draw an ExplorationResult as a Folium point map."""

import html
from collections.abc import Iterable

import folium
import pandas as pd
from folium.plugins import MarkerCluster

from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
)

BERLIN_CENTER = (52.52, 13.40)

HEART_CSS = """
<style>
.map-heart {
    font-size: 22px;
    filter: drop-shadow(0 0 1px #fff) drop-shadow(0 1px 2px rgba(0, 0, 0, 0.5));
}
.map-heart.plain-heart {
    color: #8e44ad;
}
.map-heart.rainbow-heart {
    background: linear-gradient(180deg, #e40303 0%, #ff8c00 20%, #ffed00 40%,
                                #008026 60%, #004dff 80%, #750787 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
</style>
"""

POPUP_FIELDS = [
    ("opening_hours", "Opening hours"),
    ("wheelchair", "Wheelchair"),
    ("lgbtq", "LGBTQ+"),
]


def build_map(result: ExplorationResult, overlays: Iterable[folium.MacroElement] = (),
    center: tuple[float, float] = BERLIN_CENTER, zoom: int = 10,) -> folium.Map:
    """Point map: one clustered marker per POI.
    Hovering a marker shows the name; clicking it opens a popup with the details.
    overlays: extra Folium layers drawn on top, e.g. a route from day_planning.
    """
    m = folium.Map(location=list(center), zoom_start=zoom, tiles="OpenStreetMap")

    m.get_root().header.add_child(folium.Element(HEART_CSS))

    cluster = MarkerCluster().add_to(m)

    for _, poi in result.pois.iterrows():
        folium.Marker(
            [poi["lat"], poi["lon"]],
            tooltip=_poi_name_html(poi),
            popup=folium.Popup(_popup_html(poi), max_width=300),
            icon=_heart_icon(bool(poi["lgbtq_positive"])),
        ).add_to(cluster)

    for layer in overlays:
        layer.add_to(m)

    return m


def _poi_name_html(poi: pd.Series) -> str:
    """POI name, HTML-escaped (tooltips and popups render HTML)."""
    name = poi.get("name")
    return "(no name)" if pd.isna(name) else html.escape(str(name))


def _heart_icon(rainbow: bool) -> folium.DivIcon:
    """Heart marker: rainbow for LGBTQ+ positive POIs, plain purple otherwise."""
    style = "rainbow-heart" if rainbow else "plain-heart"
    return folium.DivIcon(
        html='<i class="fa-solid fa-heart map-heart ' + style + '"></i>',
        icon_size=(24, 24),
        icon_anchor=(12, 12),
    )


def _popup_html(poi: pd.Series) -> str:
    lines = ["<b>" + _poi_name_html(poi) + "</b>"]

    for column, label in POPUP_FIELDS:
        value = poi.get(column)
        if value is not None and not pd.isna(value):
            lines.append(label + ": " + html.escape(str(value)))

    return "<br>".join(lines)
