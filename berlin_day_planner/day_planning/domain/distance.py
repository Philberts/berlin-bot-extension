import math

from pyproj import Transformer

from berlin_day_planner.data_preparation.domain.poi import POI

METRIC_CRS = "EPSG:25833"  # ETRS89 / UTM zone 33N, metric, covers Berlin
GEO_CRS = "EPSG:4326"
_TO_METRIC = Transformer.from_crs(GEO_CRS, METRIC_CRS, always_xy=True)


def distance_between_pois(from_poi: POI, to_poi: POI) -> float:
    """Straight-line distance in metres between two POIs."""
    for poi in (from_poi, to_poi):
        if not isinstance(poi, POI):
            raise TypeError("Distance can only be computed between POIs")
    x1, y1 = _TO_METRIC.transform(from_poi.lon, from_poi.lat)
    x2, y2 = _TO_METRIC.transform(to_poi.lon, to_poi.lat)
    return math.hypot(x2 - x1, y2 - y1)
