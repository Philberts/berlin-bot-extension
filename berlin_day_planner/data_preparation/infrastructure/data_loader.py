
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
