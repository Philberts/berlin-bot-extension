
"""Download and transform OpenStreetMap geographical features."""

from pathlib import Path

import pandas as pd
import osmnx as ox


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


def fetch_osm_features(cfg):
    """Fetch geographical features from OpenStreetMap."""
    return ox.features_from_place(
        "Berlin, Germany",
        tags=cfg["tags"],
    )


def transform_osm_features(gdf, cfg, *, crs_metric, crs_geo):
    """Transform OSM features into a clean tabular dataset."""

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
        .to_crs(crs_metric)
        .centroid
        .to_crs(crs_geo)
    )

    gdf["lat"] = centroids.y
    gdf["lon"] = centroids.x

    # Add missing columns.
    for col in KEEP + [cfg["subcat"]] + list(cfg["tags"]):
        if col not in gdf.columns:
            gdf[col] = pd.NA

    # Preserve LGBTQ+ metadata across all data sources.
    lgbtq_tags = [
        col for col in gdf.columns
        if col in ("lgbtq", "gay") or col.startswith("lgbtq:")
    ]

    # Select output columns.
    cols = (
        ["osm_type", "osm_id", "name", "lat", "lon"]
        + KEEP
        + [cfg["subcat"]]
        + list(cfg["tags"])
        + lgbtq_tags
    )

    cols = list(dict.fromkeys(cols))

    # Remove duplicates using the composite OSM identity.
    return pd.DataFrame(gdf[cols]).drop_duplicates(
        subset=["osm_type", "osm_id"]
    )


def save_osm_features(df, cfg, *, data_dir):
    """Save transformed OSM features to a local CSV file."""

    path = Path(data_dir) / cfg["file"]

    df.to_csv(
        path,
        sep=";",
        index=False,
        encoding="utf-8",
        lineterminator="\n",
    )


def download_source(label, cfg, *, data_dir, crs_metric, crs_geo):
    """Coordinate the download, transformation and storage of OSM data."""

    print("Downloading:", label, cfg["tags"])

    features = fetch_osm_features(cfg)

    df = transform_osm_features(
        features,
        cfg,
        crs_metric=crs_metric,
        crs_geo=crs_geo,
    )

    save_osm_features(
        df,
        cfg,
        data_dir=data_dir,
    )

    print("Saved", len(df), "objects to", Path(data_dir) / cfg["file"])
