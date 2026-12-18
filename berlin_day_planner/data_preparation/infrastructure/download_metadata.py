
"""Read and write OSM download metadata."""

import json
import datetime
from pathlib import Path


def write_info(config, label):
    """Store the download date of a data source."""
    path = Path(config["data_dir"]) / config["file_info"]

    info = {}

    if path.exists():
        with path.open(encoding="utf-8") as f:
            info = json.load(f)

    info[label] = datetime.date.today().isoformat()

    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2)


def download_date(config, label):
    """Return the recorded download date of a data source."""
    path = Path(config["data_dir"]) / config["file_info"]

    if path.exists():
        with path.open(encoding="utf-8") as f:
            return json.load(f).get(label, "unknown")

    return "unknown"
