
"""Functions for loading local geographical datasets."""

import pandas as pd
import geopandas as gpd

from config import pdict as CFG


def load_osm_points(file):
    """Load OSM points from a CSV file into a GeoDataFrame."""
    df = pd.read_csv(
        "datasets/" + file,
        sep=";",
        dtype={"addr:postcode": str}
    )

    df = df.dropna(subset=["lat", "lon"]).reset_index(drop=True)

    return gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["lon"], df["lat"]),
        crs=CFG["crs_geo"]
    )


def load_areas(file, key):
    """Load geographical polygons from a CSV file into a GeoDataFrame."""
    df = pd.read_csv("datasets/" + file, sep=";")

    gdf = gpd.GeoDataFrame(
        df[[key]],
        geometry=gpd.GeoSeries.from_wkt(df["geometry"]),
        crs=CFG["crs_geo"]
    )

    return gdf.dissolve(by=key).reset_index()[[key, "geometry"]]
