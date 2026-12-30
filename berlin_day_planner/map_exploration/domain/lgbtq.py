"""Which POIs are tagged as LGBTQ+ positive in OSM."""

import pandas as pd


def _lgbtq_columns(pois: pd.DataFrame) -> list[str]:
    """OSM tag columns about LGBTQ+: lgbtq, lgbtq:<group> and the older gay tag."""
    return [c for c in pois.columns if c == "lgbtq" or c.startswith("lgbtq:") or c == "gay"]


def is_lgbtq_positive(pois: pd.DataFrame) -> pd.Series:
    """True for every POI with at least one LGBTQ+ tag that is not "no".
    Values like primary, welcome, friendly, only or yes count as positive.
    """
    tags = pois[_lgbtq_columns(pois)]

    return (tags.notna() & (tags != "no")).any(axis=1)
