
"""Read and write OSM download metadata."""

import os
import json
import datetime


def write_info(config, label):
    """Store the download date of a data source."""
    path = "datasets/" + config["file_info"]

    info = {}

    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            info = json.load(f)

    info[label] = datetime.date.today().isoformat()

    with open(path, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)


def download_date(config, label):
    """Return the recorded download date of a data source."""
    path = "datasets/" + config["file_info"]

    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f).get(label, "unknown")

    return "unknown"
