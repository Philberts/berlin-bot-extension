import folium
import pytest
from folium.plugins import MarkerCluster

from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.map_exploration.domain.map_selection import (
    MapSelection,
)
from berlin_day_planner.map_exploration.infrastructure.folium_map import (
    build_map,
)
from berlin_day_planner.map_exploration.infrastructure.fake_poi_repository import (
    FakePoiRepository,
    sample_pois,
)

CATEGORY_COLUMNS = {"LGBTQ+ places": "kind", "Culture": "kind"}


@pytest.fixture
def result():
    explorer = MapExplorer(FakePoiRepository(), CATEGORY_COLUMNS)
    return explorer.explore(MapSelection("LGBTQ+ places", "PLZ"))


def _layers(m, layer_type):
    """All child layers of a given type, also inside a MarkerCluster."""
    found = []
    for child in m._children.values():
        if isinstance(child, layer_type):
            found.append(child)
        found.extend(
            c for c in child._children.values() if isinstance(c, layer_type)
        )
    return found


def test_returns_folium_map(result):
    assert isinstance(build_map(result), folium.Map)


def test_one_marker_per_poi_in_a_cluster(result):
    m = build_map(result)

    assert len(_layers(m, MarkerCluster)) == 1
    assert len(_layers(m, folium.Marker)) == 4


def test_every_marker_has_a_popup(result):
    markers = _layers(build_map(result), folium.Marker)

    assert all(
        any(isinstance(c, folium.Popup) for c in marker._children.values())
        for marker in markers
    )


def _heart_classes(m):
    """CSS class of the heart of every marker, in POI order."""
    classes = []
    for marker in _layers(m, folium.Marker):
        for child in marker._children.values():
            if isinstance(child, folium.DivIcon):
                html = child.options["html"]
                classes.append("rainbow-heart" if "rainbow-heart" in html else "heart")
    return classes


def test_every_marker_is_a_heart(result):
    assert len(_heart_classes(build_map(result))) == 4


def test_lgbtq_positive_places_get_a_rainbow_heart(result):
    # test POIs: lgbtq = primary, welcome, missing, primary
    assert _heart_classes(build_map(result)) == [
        "rainbow-heart", "rainbow-heart", "heart", "rainbow-heart"
    ]


def test_source_without_lgbtq_tags_has_no_rainbow_hearts():
    repository = FakePoiRepository(pois={"Culture": sample_pois().drop(columns="lgbtq")})
    explorer = MapExplorer(repository, CATEGORY_COLUMNS)
    result = explorer.explore(MapSelection("Culture", "PLZ"))

    assert _heart_classes(build_map(result)) == ["heart"] * 4


def test_escapes_html_in_names(result):
    html = build_map(result).get_root().render()

    assert "Cafe &lt;B&gt;" in html
    assert "Cafe <B>" not in html


def test_popup_shows_details(result):
    html = build_map(result).get_root().render()

    assert "Mo-Fr 18:00-02:00" in html
    assert "Wheelchair: yes" in html


def test_popup_skips_missing_details(result):
    html = build_map(result).get_root().render()

    assert "Opening hours: None" not in html
    assert "Opening hours: nan" not in html


def test_overlays_are_added(result):
    route = folium.PolyLine([[52.50, 13.42], [52.49, 13.43]])
    m = build_map(result, overlays=[route])

    assert len(_layers(m, folium.PolyLine)) == 1
