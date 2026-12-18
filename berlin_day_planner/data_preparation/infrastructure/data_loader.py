
"""Functions for loading local geographical datasets."""

from pathlib import Path

import pandas as pd
import geopandas as gpd


def load_osm_points(file, *, data_dir, crs_geo):
    """Load OSM points from a CSV file into a GeoDataFrame."""
    df = pd.read_csv(
        Path(data_dir) / file,
        sep=";",
        dtype={"addr:postcode": str}
    )

    df = df.dropna(subset=["lat", "lon"]).reset_index(drop=True)

    return gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["lon"], df["lat"]),
        crs=crs_geo
    )


def load_areas(file, key, *, data_dir, crs_geo):
    """Load geographical polygons from a CSV file into a GeoDataFrame."""
    df = pd.read_csv(
        Path(data_dir) / file,
        sep=";"
    )

    gdf = gpd.GeoDataFrame(
        df[[key]],
        geometry=gpd.GeoSeries.from_wkt(df["geometry"]),
        crs=crs_geo
    )

    return gdf.dissolve(by=key).reset_index()[[key, "geometry"]]
