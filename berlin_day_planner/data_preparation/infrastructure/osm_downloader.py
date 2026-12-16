
"""Download and transform OpenStreetMap geographical features."""

import pandas as pd
import osmnx as ox

from config import pdict


KEEP = [
    "name",
    "cuisine",
    "brand",
    "operator",
    "access",
    "opening_hours",
    "wheelchair",
    "addr:postcode",
]


def download_source(label, cfg):
    """Download OSM objects of one source and store them as CSV."""

    print("Downloading:", label, cfg["tags"])

    gdf = ox.features_from_place(
        "Berlin, Germany",
        tags=cfg["tags"],
    )

    # Convert the OSM index into identifier columns.
    gdf = gdf.reset_index()
    gdf = gdf.rename(
        columns={
            gdf.columns[0]: "osm_type",
            gdf.columns[1]: "osm_id",
        }
    )

    # Keep objects with at least one non-negative LGBTQ+ tag.
    if cfg.get("drop_no"):
        tags = [t for t in cfg["tags"] if t in gdf.columns]

        gdf = gdf[
            (gdf[tags].notna() & (gdf[tags] != "no")).any(axis=1)
        ].copy()

    # Derive the kind from the first available OSM category.
    if cfg["subcat"] == "kind":
        types = [
            "amenity", "shop", "leisure", "tourism",
            "office", "healthcare", "club", "craft", "historic",
        ]

        types = [t for t in types if t in gdf.columns]
        gdf["kind"] = gdf[types].bfill(axis=1).iloc[:, 0]

    # Convert each geometry into a representative point.
    centroids = (
        gdf.geometry
        .to_crs(pdict["crs_metric"])
        .centroid
        .to_crs(pdict["crs_geo"])
    )

    gdf["lat"] = centroids.y
    gdf["lon"] = centroids.x

    # Add missing columns required by downstream consumers.
    for col in KEEP + [cfg["subcat"]] + list(cfg["tags"]):
        if col not in gdf.columns:
            gdf[col] = pd.NA

    # Select output columns and remove duplicate column names.
    cols = (
        ["osm_type", "osm_id", "name", "lat", "lon"]
        + KEEP
        + [cfg["subcat"]]
        + list(cfg["tags"])
    )

    cols = list(dict.fromkeys(cols))

    # Remove duplicates using the composite OSM identity.
    df = pd.DataFrame(gdf[cols]).drop_duplicates(
        subset=["osm_type", "osm_id"]
    )

    df.to_csv(
        "datasets/" + cfg["file"],
        sep=";",
        index=False,
        encoding="utf-8",
    )

    print("Saved", len(df), "objects to datasets/" + cfg["file"])
