
"""Spatial operations for geographical data preparation."""

import geopandas as gpd


def assign_area(gdf_points, gdf_areas, key):
    """Assign a geographical area (PLZ or Bezirk) to each POI.

    Points outside all areas or on their boundaries remain unmatched.
    If multiple areas match a point, keep the first match.
    """
    joined = gpd.sjoin(
        gdf_points,
        gdf_areas[[key, "geometry"]],
        how="left",
        predicate="within"
    )

    joined = joined[~joined.index.duplicated(keep="first")]

    return joined.drop(columns="index_right")
