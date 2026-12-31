from berlin_day_planner.map_exploration.domain.poi_details import (
    poi_details,
    pois_in_area,
)


def test_details_columns(points):
    details = poi_details(points, category_column="kind", area_key="PLZ")

    assert details.columns.tolist() == [
        "name", "kind", "PLZ", "opening_hours", "wheelchair", "lgbtq"
    ]


def test_details_skip_missing_columns(points):
    reduced = points.drop(columns=["wheelchair", "lgbtq"])

    details = poi_details(reduced, category_column="kind", area_key="PLZ")

    assert "wheelchair" not in details.columns
    assert "lgbtq" not in details.columns


def test_details_name_fallback(points):
    details = poi_details(points, category_column="kind", area_key="PLZ")

    assert "Unnamed place" in details["name"].tolist()


def test_details_sorted_by_name(points):
    details = poi_details(points, category_column="kind", area_key="PLZ")

    assert details["name"].tolist() == sorted(details["name"].tolist())


def test_pois_in_area(points):
    result = pois_in_area(points, "PLZ", 10999)

    assert len(result) == 3


def test_pois_in_area_without_pois(points):
    result = pois_in_area(points, "PLZ", 12043)

    assert result.empty

def test_details_include_lgbtq_group_columns(points):
    details = poi_details(points, category_column="kind", area_key="PLZ")

    for column in (
        "lgbtq:lesbian",
        "lgbtq:gay",
        "lgbtq:queer",
        "lgbtq:trans",
        "lgbtq:bi",
    ):
        if column in points.columns:
            assert column in details.columns
