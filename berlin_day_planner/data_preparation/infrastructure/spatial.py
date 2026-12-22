
"""Spatial operations for geographical data preparation."""

import geopandas as gpd
import pandas as pd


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


def find_nearby_named_pairs(
    gdf_points: gpd.GeoDataFrame,
    *,
    crs_metric: str,
    distance_m: float,
) -> pd.DataFrame:
    """Find unique pairs of nearby POIs with non-missing names."""

    named = gdf_points.loc[
        gdf_points["name"].notna(),
        ["name", "geometry"],
    ].to_crs(crs_metric)

    pairs = gpd.sjoin(
        named,
        named,
        predicate="dwithin",
        distance=distance_m,
    )

    unique_pairs = pairs.loc[
        pairs.index < pairs["index_right"],
        ["name_left", "name_right"],
    ]

    return pd.DataFrame(unique_pairs).reset_index(drop=True)
