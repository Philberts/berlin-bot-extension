import pandas as pd
from geopandas import GeoDataFrame

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
)
from berlin_day_planner.shared.shared_constants import METRIC_CRS

DEFAULT_N = 3


def get_nearest_neighbors(
    poi: POI,
    current_poi_selection: ExplorationResult,
    n_neighbors: int = DEFAULT_N,
) -> list[POI]:
    """
    Returns the n nearest POIs (n = n_neighbors)  relative to the given POI
    within the current POI selection, sorted by ascending distance.

    POI coordinates are stored as latitude/longitude in degrees (geographic CRS,
    EPSG:4326). Degrees are angular units, so distances on them are not in meters.
    For the distance calculation the POIs are therefore projected to a metric CRS
    (flat, units in meters). The result is the straight-line distance, not the
    walking or routing distance.
    """

    def _validate_n_neighbors(n_neighbors: int) -> int:
        """Checks if n_neighbors is a positive integer"""
        if not isinstance(n_neighbors, int):
            raise TypeError("Neighbors must be integer")
        elif n_neighbors <= 0:
            raise ValueError("Neighbors must be a positive integer")
        return n_neighbors

    if not isinstance(current_poi_selection.pois, GeoDataFrame):
        raise TypeError(
            "Cannot calculate nearest neighbors if selection is not a GeoDataFrame"
        )

    places = current_poi_selection.pois  # gpd.GeoDataFrame in geographic CRS
    projected = places.to_crs(METRIC_CRS)  # same, but coordinates in meters

    _validate_n_neighbors(n_neighbors)
    # Check if enough "neighbors" possible in selection
    if len(places) < n_neighbors:
        n_neighbors = len(places)  # override neighbors to selection length

    # Boolean mask: True for the row of the origin POI
    is_origin = places["place_id"] == poi.place_id
    if not is_origin.any():
        raise ValueError(f"""
        Unknown POI that is not in current selection: {poi.name} {poi.place_id}""")
    # Origin geometry in metric CRS
    origin_geom = projected.loc[is_origin, "geometry"].iloc[0]

    # Candidates: all POIs except the origin
    candidates = places.loc[~is_origin].copy()
    # Straight-line distance in meters from  origin to each candidate
    candidates["distance_m"] = projected.loc[candidates.index, "geometry"].distance(
        origin_geom
    )

    # Closest first; place_id as tie-breaker for a deterministic order
    nearest = candidates.sort_values(["distance_m", "place_id"]).head(n_neighbors)

    # Make NaN values explicit, so the creation of POI would fail
    lats = nearest["lat"].to_numpy(dtype=float, na_value=float("nan"))
    lons = nearest["lon"].to_numpy(dtype=float, na_value=float("nan"))

    # TODO: Move the missing-name fallback to a constant in data_preparation.domain.poi.
    return [
        POI(
            osm_type=str(osm_type),
            osm_id=str(osm_id),
            name="Unnamed place" if pd.isna(name) else str(name),
            kind="" if pd.isna(kind) else str(kind),
            lat=float(lat),
            lon=float(lon),
        )
        for osm_type, osm_id, name, kind, lat, lon in zip(
            nearest["osm_type"],
            nearest["osm_id"],
            nearest["name"],
            nearest["kind"],
            lats,
            lons,
            strict=True,  # makes a mismatch fail
        )
    ]
