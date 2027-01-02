"""Convert tabular point data into POI domain objects."""

import pandas as pd

from berlin_day_planner.data_preparation.domain.poi import POI


def to_pois(points: pd.DataFrame) -> list[POI]:
    """Convert point records into POI domain objects.

    Accepts DataFrames and GeoDataFrames containing OSM attributes
    and geographical coordinates.

    Geometry and place_id columns are not required.
    Missing descriptive values are passed to the domain factory
    as None. The original row order is preserved.
    """
    pois = []

    for row in points.itertuples(index=False):
        kind = getattr(row, "kind", None)

        poi = POI.create(
            osm_type=str(row.osm_type),
            osm_id=str(row.osm_id),
            name=str(row.name) if pd.notna(row.name) else None,
            kind=str(kind) if pd.notna(kind) else None,
            lat=float(row.lat),
            lon=float(row.lon),
        )

        pois.append(poi)

    return pois
