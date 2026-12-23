from __future__ import annotations

import pandas as pd


def search_places(
    places: pd.DataFrame,
    query: str,
    max_results: int = 25,
) -> tuple[pd.DataFrame, int]:
    """Search POIs by name or kind and return sorted, unique matches.

    The first item is capped to ``max_results``; the integer is the number of
    unique matches before capping.
    """
    if not isinstance(max_results, int):
        raise TypeError("Maximum results must be an integer")
    if max_results <= 0:
        raise ValueError("Maximum results must be positive")
    if not isinstance(query, str):
        raise TypeError("Search query must be a string")

    query = query.strip()
    required_columns = {"place_id", "name", "kind"}
    if not query or not required_columns.issubset(places.columns):
        return places.iloc[0:0].copy(), 0

    names = places["name"].fillna("").astype(str)
    kinds = places["kind"].fillna("").astype(str)
    mask = names.str.contains(query, case=False, regex=False) | kinds.str.contains(
        query, case=False, regex=False
    )
    matches = places.loc[mask].drop_duplicates("place_id")
    total = len(matches)
    matches = matches.sort_values("name").head(max_results).copy()
    return matches.reset_index(drop=True), total
