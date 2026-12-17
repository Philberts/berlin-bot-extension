
"""Data quality reporting for OSM datasets."""

import geopandas as gpd
import pandas as pd


class QualityReport:
    """Represent the results of OSM data quality checks."""

    def __init__(self, rows):
        self._rows = rows

    @classmethod
    def generate(
        cls,
        gdf_points,
        gdf_areas,
        subcat=None,
        *,
        crs_metric,
        dup_distance_m,
        berlin_lat,
        berlin_lon,
    ):
        """Generate a quality report for a prepared OSM dataset."""
        n = len(gdf_points)

        def share(k, total):
            return (
                "{} of {} ({:.1f} %)".format(k, total, 100 * k / total)
                if total else "no data"
            )

        rows = [
            ("Number of objects", str(n)),
            (
                "Objects without name",
                share(int(gdf_points["name"].isna().sum()), n)
            )
        ]

        if subcat and subcat in gdf_points.columns:
            rows.append((
                "Objects without " + subcat,
                share(int(gdf_points[subcat].isna().sum()), n)
            ))

        # Near-duplicates
        named = gdf_points.loc[
            gdf_points["name"].notna(), ["name", "geometry"]
        ].to_crs(crs_metric)

        pairs = gpd.sjoin(
            named,
            named,
            predicate="dwithin",
            distance=dup_distance_m
        )

        pairs = pairs[
            (pairs.index < pairs["index_right"])
            & (pairs["name_left"] == pairs["name_right"])
        ]

        rows.append((
            "Near-duplicates (pairs with same name, within {} m)".format(
                dup_distance_m
            ),
            str(len(pairs))
        ))

        # Geographical checks
        rows.append((
            "Points outside all PLZ areas",
            str(int(gdf_points["PLZ"].isna().sum()))
        ))

        plausible = (
            gdf_points.geometry.y.between(*berlin_lat)
            & gdf_points.geometry.x.between(*berlin_lon)
        )

        rows.append((
            "Implausible coordinates",
            str(int((~plausible).sum()))
        ))

        # Postal code consistency
        has_pc = gdf_points["addr:postcode"].notna()

        rows.append((
            "Objects with addr:postcode",
            share(int(has_pc.sum()), n)
        ))

        both = gdf_points[
            has_pc & gdf_points["PLZ"].notna()
        ]

        same = (
            pd.to_numeric(both["addr:postcode"], errors="coerce")
            == both["PLZ"]
        )

        rows.append((
            "addr:postcode equals PLZ of spatial join",
            share(int(same.sum()), len(both))
        ))

        # Areas without POIs
        empty = ~gdf_areas["PLZ"].isin(gdf_points["PLZ"])

        rows.append((
            "PLZ areas without any object",
            share(int(empty.sum()), len(gdf_areas))
        ))

        return cls(rows)

    def to_dataframe(self):
        """Return the quality report as a DataFrame."""
        return pd.DataFrame(
            self._rows,
            columns=["Check", "Result"]
        )
