"""
Contains the class DayPlanner. Detail will follow.
This all follows Test Driven Development. We first write tests, before we
code anything here.
"""

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.map_exploration.application.map_explorer import (
    ExplorationResult,
)

METRIC_CRS = "EPSG:25833"  # ETRS89 / UTM zone 33N, metric, covers Berlin


class DayPlan:
    """
    According to initial class diagram:
    -stops : list~POI~
    +add(poi)
    +remove(poi)
    +add_route(route : Route)
    +find_nearest_neighbors(origin, limit) list~POI~
    +reorder(poi, target_pos)
    +clear_plan()
    """

    def __init__(self, stops: list[POI] | None = None, n_neighbors: int = 5) -> None:
        self.stops = stops if stops is not None else []
        self.n_neighbors = self._validate_n_neighbors(n_neighbors)

    def _validate_n_neighbors(self, n_neighbors: int) -> int:
        """Checks if n_neighbors is a positive integer"""
        if not isinstance(n_neighbors, int):
            raise TypeError("Neighbors must be a positive integer")
        elif n_neighbors <= 0:
            raise ValueError("Neighbors must be a positive integer")
        return n_neighbors

    def add(self, poi: POI) -> None:
        """Appends POIs to the DayPlan.stops list. Allows duplicate entries"""
        if not isinstance(poi, POI):
            raise TypeError("Stops that are added to DayPlan must be of type POI")
        self.stops.append(poi)

    def remove(self, index: int) -> None:
        """Removes a POI from DayPlan.stops list, according to index given"""
        if not isinstance(index, int):
            raise TypeError("Index must be of type int")
        if index < 0 or index >= len(self.stops):
            raise IndexError("Index is outside the stops list")
        self.stops.pop(index)

    def clear_plan(self) -> None:
        """Empty the DayPlan.stops list"""
        self.stops.clear()

    def reorder(self, poi: POI, target_pos: int):
        """Moves a POI from DayPlan.stops into a given target position"""
        if not isinstance(poi, POI):
            raise TypeError("POIs to be reordered in DayPlan must be of type POI")
        if not isinstance(target_pos, int):
            raise TypeError("Target position for reordering must be of type int")
        if target_pos < 0:
            raise ValueError("Target position must be non-negative")
        if target_pos > (len(self.stops) - 1):
            raise IndexError("Cannot reorder into a position that exceeds the list")
        if poi not in self.stops:
            raise ValueError("POI that shall be reordered is not in stops list")
        # Find index of start_poi
        idx = self.stops.index(poi)
        # Pop element from stops list
        poi = self.stops.pop(idx)
        # Insert Element at target position
        self.stops.insert(target_pos, poi)

    def get_nearest_neighbors(
        self,
        poi: POI,
        current_poi_selection: ExplorationResult,
        n_neighbors: int | None = None,
    ) -> list[POI]:
        """
        Returns the n nearest POIs (n = self.n_neighbors)  relative to the given POI
        within the current POI selection, sorted by ascending distance.

        POI coordinates are stored as latitude/longitude in degrees (geographic CRS,
        EPSG:4326). Degrees are angular units, so distances on them are not in meters.
        For the distance calculation the POIs are therefore projected to a metric CRS
        (flat, units in meters). The result is the straight-line distance, not the
        walking or routing distance.
        """
        places = current_poi_selection.pois  # gpd.GeoDataFrame in geographic CRS
        projected = places.to_crs(METRIC_CRS)  # same, but coordinates in meters

        # Validate Parameter n_neighbours if given in function
        if n_neighbors is not None:
            self._validate_n_neighbors(n_neighbors)
        # If parameter not given, choose class attribute
        if n_neighbors is None:
            n_neighbors = self.n_neighbors
        # Check if enough "neighbors" possible in selection
        if len(places) < n_neighbors:
            n_neighbors = len(places)  # override neighbors to selection length

        # Boolean mask: True for the row of the origin POI
        is_origin = places["place_id"] == poi.place_id
        if not is_origin.any():
            raise ValueError(f"Unknown DayPlan origin POI: {poi.name} {poi.place_id}")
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

        return [
            POI(
                osm_type=str(osm_type),
                osm_id=str(osm_id),
                name=str(name),
                kind=str(kind),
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
                strict=True, # makes a mismatch fail
            )
        ]


# def nearest_day_planner_places(places, origin_id, excluded_ids, limit=5):
#     """Return up to <limit> unvisited places nearest to origin, ordered by
#  metric distance."""
#     projected = places.to_crs(CFG["crs_metric"])
#     origin = projected.loc[places["place_id"] == origin_id, "geometry"]
#     if origin.empty:
#         raise ValueError("Unknown day-planner origin: " + str(origin_id))

#     candidates = places.loc[~places["place_id"].isin(excluded_ids)].copy()
#     if candidates.empty:
#         candidates["distance_m"] = pd.Series(dtype=float)
#         return candidates

#     candidate_geometry = projected.loc[candidates.index, "geometry"]
#     candidates["distance_m"] = candidate_geometry.distance(origin.iloc[0])
#     return candidates.sort_values(["distance_m", "place_id"]).head(limit)


# def day_planner_distance(places, from_id, to_id):
#     """Straight-line distance in metres between two planner places."""
#     projected = places.set_index("place_id").to_crs(CFG["crs_metric"])
#     return projected.loc[from_id, "geometry"].distance(projected.loc[to_id,
# "geometry"])


# def day_plan_table(places, plan_ids):
#     """The stops of the day plan as a table (for the chat assistant)."""
#     rows = places.set_index("place_id").loc[plan_ids]
#     cols = [c for c in ("name", "kind", "lgbtq", "source", "opening_hours",
# "wheelchair") if c in rows.columns]
#     plan = rows[cols].reset_index(drop=True)
#     plan.insert(0, "stop", range(1, len(plan) + 1))
#     plan["distance_from_previous_m"] = [pd.NA] + [round(day_planner_distance
# (places, a, b))
#                                             for a, b in zip(plan_ids, plan_ids[1:])]
#     return plan

#     def export(self):
#         pass
