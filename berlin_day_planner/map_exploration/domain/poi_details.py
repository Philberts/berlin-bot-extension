"""Information about single POIs for the place list and the map popups."""

import pandas as pd


# Shown if the data source has them
DETAIL_COLUMNS = ["opening_hours", "wheelchair", "lgbtq"]

UNNAMED = "Unnamed place"


def poi_details(points: pd.DataFrame, category_column: str, area_key: str) -> pd.DataFrame:
    """Table of POIs for the user: name, category, area and details, sorted by name."""
    wanted = ["name", category_column, area_key] + DETAIL_COLUMNS
    columns = [c for c in dict.fromkeys(wanted) if c in points.columns]

    details = pd.DataFrame(points[columns]).copy()
    details["name"] = details["name"].fillna(UNNAMED)

    return details.sort_values("name").reset_index(drop=True)


def pois_in_area(points: pd.DataFrame, area_key: str, area_value: int | str) -> pd.DataFrame:
    """POIs inside one area."""
    return points[points[area_key] == area_value]
