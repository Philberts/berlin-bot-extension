"""Data quality reporting for OSM datasets."""

from dataclasses import dataclass

import geopandas as gpd
import pandas as pd


@dataclass(frozen=True)
class QualityReport:
    """Immutable results of OSM data quality checks."""

    n_objects: int
    n_without_name: int
    subcategory: str | None
    n_without_subcategory: int | None
    n_near_duplicates: int
    dup_distance_m: float
    n_outside_plz: int
    n_implausible_coordinates: int
    n_with_postcode: int
    n_comparable_postcodes: int
    n_matching_postcodes: int
    n_plz_areas: int
    n_empty_plz_areas: int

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

        # Object completeness
        n_objects = len(gdf_points)
        n_without_name = int(gdf_points["name"].isna().sum())

        subcategory = None
        n_without_subcategory = None

        if subcat and subcat in gdf_points.columns:
            subcategory = subcat
            n_without_subcategory = int(
                gdf_points[subcat].isna().sum()
            )

        # Near-duplicates
        named = gdf_points.loc[
            gdf_points["name"].notna(), ["name", "geometry"]
        ].to_crs(crs_metric)

        pairs = gpd.sjoin(
            named,
            named,
            predicate="dwithin",
            distance=dup_distance_m,
        )

        pairs = pairs[
            (pairs.index < pairs["index_right"])
            & (pairs["name_left"] == pairs["name_right"])
        ]

        n_near_duplicates = len(pairs)

        # Geographical checks
        n_outside_plz = int(gdf_points["PLZ"].isna().sum())

        plausible = (
            gdf_points.geometry.y.between(*berlin_lat)
            & gdf_points.geometry.x.between(*berlin_lon)
        )

        n_implausible_coordinates = int((~plausible).sum())

        # Postal code consistency
        has_pc = gdf_points["addr:postcode"].notna()

        n_with_postcode = int(has_pc.sum())

        both = gdf_points[
            has_pc & gdf_points["PLZ"].notna()
        ]

        same = (
            pd.to_numeric(both["addr:postcode"], errors="coerce")
            == both["PLZ"]
        )

        n_comparable_postcodes = len(both)
        n_matching_postcodes = int(same.sum())

        # Areas without POIs
        empty = ~gdf_areas["PLZ"].isin(gdf_points["PLZ"])

        n_plz_areas = len(gdf_areas)
        n_empty_plz_areas = int(empty.sum())

        return cls(
            n_objects=n_objects,
            n_without_name=n_without_name,
            subcategory=subcategory,
            n_without_subcategory=n_without_subcategory,
            n_near_duplicates=n_near_duplicates,
            dup_distance_m=dup_distance_m,
            n_outside_plz=n_outside_plz,
            n_implausible_coordinates=n_implausible_coordinates,
            n_with_postcode=n_with_postcode,
            n_comparable_postcodes=n_comparable_postcodes,
            n_matching_postcodes=n_matching_postcodes,
            n_plz_areas=n_plz_areas,
            n_empty_plz_areas=n_empty_plz_areas,
        )

    def to_dataframe(self) -> pd.DataFrame:
        """Format the quality metrics as a presentation table."""

        def share(k, total):
            return (
                "{} of {} ({:.1f} %)".format(k, total, 100 * k / total)
                if total else "no data"
            )

        rows = [
            ("Number of objects", str(self.n_objects)),
            (
                "Objects without name",
                share(self.n_without_name, self.n_objects),
            ),
        ]

        if self.subcategory is not None:
            rows.append((
                "Objects without " + self.subcategory,
                share(self.n_without_subcategory, self.n_objects),
            ))

        rows.extend([
            (
                "Near-duplicates (pairs with same name, within {} m)".format(
                    self.dup_distance_m
                ),
                str(self.n_near_duplicates),
            ),
            (
                "Points outside all PLZ areas",
                str(self.n_outside_plz),
            ),
            (
                "Implausible coordinates",
                str(self.n_implausible_coordinates),
            ),
            (
                "Objects with addr:postcode",
                share(self.n_with_postcode, self.n_objects),
            ),
            (
                "addr:postcode equals PLZ of spatial join",
                share(
                    self.n_matching_postcodes,
                    self.n_comparable_postcodes,
                ),
            ),
            (
                "PLZ areas without any object",
                share(
                    self.n_empty_plz_areas,
                    self.n_plz_areas,
                ),
            ),
        ])

        return pd.DataFrame(
            rows,
            columns=["Check", "Result"],
        )
