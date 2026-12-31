

"""Build the information provided to the Chat Assistant."""

import pandas as pd

MAX_PLACES = 200

LGBTQ_GROUPS = {
    "lgbtq:lesbian": "lesbian",
    "lgbtq:gay": "gay",
    "lgbtq:queer": "queer",
    "lgbtq:trans": "trans",
    "lgbtq:bi": "bi",
}

DETAIL_COLUMNS = ["opening_hours", "wheelchair", "lgbtq"]


class ContextBuilder:
    """Convert Map Exploration and Data Preparation results into LLM context."""

    def build(self, result, quality, day_plan=None) -> str:
        """Build a text summary of the current exploration."""

        selection = result.selection

        summary = [
            "CURRENT MAP EXPLORATION",
            "Data source: " + selection.source_label,
            "Category filter: " + selection.category,
            "Area unit: " + selection.area_key,
            "Number of places: " + str(len(result.pois)),
            "",
            "AREA INDICATOR",
            self._indicator_summary(result),
            "",
            "DATA QUALITY",
            self._quality_summary(quality),
            "",
            "PLACES",
            self._place_list(result),
        ]

        if day_plan is not None:
            summary.extend(["", "DAY PLAN", str(day_plan)])

        return "\n".join(summary)

    def _indicator_summary(self, result) -> str:
        """Format the POI counts and ranking by area."""

        indicator = result.indicator
        ranking = indicator.ranking()

        if ranking.empty:
            return "No areas contain places for this selection."

        return (
            "Areas with places, highest count first:\n"
            + ranking.to_csv(index=False)
            + "\nAreas without places: "
            + str(indicator.areas_without_pois())
            + " of "
            + str(len(indicator.table))
        )

    def _quality_summary(self, quality) -> str:
        """Format the data quality report."""

        return quality.to_dataframe().to_csv(index=False)

    def _place_list(self, result) -> str:
        """Build a concise place list from curated POI details."""

        places = result.details.copy()

    # Combine individual LGBTQ group columns into one readable field.
        group_columns = [
            column
            for column in LGBTQ_GROUPS
            if column in places.columns
        ]

        if group_columns:
            places["lgbtq_groups"] = places[group_columns].apply(
                self._lgbtq_groups,
                axis=1,
            )
            places = places.drop(columns=group_columns)

        # Exclude unnamed places from the information sent to the LLM.
        places = places.loc[places["name"] != "Unnamed place"]

        # Limit the number of places sent to the LLM.
        if len(places) > MAX_PLACES:
            places = places.sample(n=MAX_PLACES, random_state=0)

        return (
            places.to_csv(index=False)
            if not places.empty
            else "No named places available."
    )

    @staticmethod
    def _lgbtq_groups(row) -> str:
        """Extract LGBTQ+ group tags that have a positive value."""

        groups = []

        for column, group in LGBTQ_GROUPS.items():
            if column not in row.index:
                continue

            value = row[column]

            if pd.notna(value) and str(value).lower() != "no":
                groups.append(group)

        return ", ".join(groups)
