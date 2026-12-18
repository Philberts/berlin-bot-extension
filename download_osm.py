
"""
Download one CSV file per OSM data source defined in config.py.

Usage:
    python download_osm.py
    python download_osm.py Restaurants

The app never calls the Overpass API itself.
Run this script separately to update the local datasets.
"""

import sys

from config import pdict

from berlin_day_planner.data_preparation.infrastructure.osm_downloader import (
    download_source,
)
from berlin_day_planner.data_preparation.infrastructure.download_metadata import (
    write_info,
)


if __name__ == "__main__":
    labels = sys.argv[1:] or list(pdict["sources"].keys())

    for label in labels:
        download_source(
            label,
            pdict["sources"][label],
            data_dir=pdict["data_dir"],
            crs_metric=pdict["crs_metric"],
            crs_geo=pdict["crs_geo"],
        )

        write_info(pdict, label)
