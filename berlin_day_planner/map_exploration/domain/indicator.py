"""Number of POIs per area (Glossary: Indicator)."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Indicator:
    """Value object: one row per area with the number of POIs in it.
    table columns: <area_key>, count
    """

    area_key: str
    table: pd.DataFrame

    def ranking(self) -> pd.DataFrame:
        """Areas with at least one POI, highest count first."""
        ranked = self.table[self.table["count"] > 0]
        ranked = ranked.sort_values(
            ["count", self.area_key], ascending=[False, True]
        )
        return ranked.reset_index(drop=True)

    def top(self, n: int = 3) -> pd.DataFrame:
        """The n areas with the most POIs."""
        return self.ranking().head(n)

    def areas_without_pois(self) -> int:
        """Number of areas that contain no POI of the current selection."""
        return int((self.table["count"] == 0).sum())


def calculate_indicator(points: pd.DataFrame, areas: pd.DataFrame, area_key: str) -> Indicator:
    """Count POIs per area."""
    counts = points.groupby(area_key).size().rename("count").reset_index()

    table = pd.DataFrame(areas[[area_key]]).merge(counts, on=area_key, how="left")
    table["count"] = table["count"].fillna(0).astype(int)

    return Indicator(area_key=area_key, table=table)
