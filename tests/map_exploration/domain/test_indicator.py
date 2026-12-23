import geopandas as gpd
from shapely.geometry import Point

from berlin_day_planner.map_exploration.domain.indicator import (
    calculate_indicator,
)


def test_counts_pois_per_area(points, plz):
    indicator = calculate_indicator(points, plz, "PLZ")

    counts = dict(zip(indicator.table["PLZ"], indicator.table["count"]))
    assert counts == {10999: 3, 12043: 0}


def test_keeps_areas_without_pois(points, plz):
    indicator = calculate_indicator(points, plz, "PLZ")

    assert len(indicator.table) == len(plz)
    assert indicator.areas_without_pois() == 1


def test_ranking_highest_count_first_without_empty_areas(points, plz):
    indicator = calculate_indicator(points, plz, "PLZ")
    ranking = indicator.ranking()

    assert ranking["PLZ"].tolist() == [10999]


def test_top_returns_the_areas_with_the_most_pois(plz):
    pois = gpd.GeoDataFrame(
        {"PLZ": [10999, 12043, 12043]},
        geometry=[Point(13.42, 52.50), Point(13.44, 52.48), Point(13.44, 52.48)],
        crs="EPSG:4326",
    )
    indicator = calculate_indicator(pois, plz, "PLZ")

    assert indicator.top(1)["PLZ"].tolist() == [12043]


def test_top_returns_fewer_areas_if_not_enough_have_pois(points, plz):
    indicator = calculate_indicator(points, plz, "PLZ")

    assert indicator.top(5)["PLZ"].tolist() == [10999]


def test_works_for_districts(points, districts):
    indicator = calculate_indicator(points, districts, "Bezirk")

    assert indicator.table["count"].tolist() == [3]
    assert indicator.area_key == "Bezirk"


def test_empty_pois(points, plz):
    no_pois = points.iloc[0:0]

    indicator = calculate_indicator(no_pois, plz, "PLZ")

    assert indicator.table["count"].tolist() == [0, 0]
    assert indicator.ranking().empty
