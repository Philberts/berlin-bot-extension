
import datetime
import json

import pytest

from config import pdict

from berlin_day_planner.data_preparation.infrastructure.download_metadata import (
    write_info,
    download_date,
)


@pytest.fixture
def metadata_path(tmp_path, monkeypatch):
    """Create an isolated location for download metadata."""
    datasets = tmp_path / "datasets"
    datasets.mkdir()

    monkeypatch.chdir(tmp_path)

    return datasets / pdict["file_info"]


def test_write_info_creates_metadata_file(metadata_path):
    write_info(pdict, "Culture")

    assert metadata_path.exists()


def test_write_info_stores_download_date(metadata_path):
    write_info(pdict, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Culture"] == datetime.date.today().isoformat()


def test_write_info_preserves_other_sources(metadata_path):
    metadata_path.write_text(
        json.dumps({"Restaurants": "2026-01-01"}),
        encoding="utf-8"
    )

    write_info(pdict, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Restaurants"] == "2026-01-01"
    assert info["Culture"] == datetime.date.today().isoformat()


def test_write_info_updates_existing_source(metadata_path):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8"
    )

    write_info(pdict, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Culture"] == datetime.date.today().isoformat()


def test_download_date_returns_stored_date(metadata_path):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8"
    )

    assert download_date(pdict, "Culture") == "2026-01-01"


def test_download_date_unknown_source(metadata_path):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8"
    )

    assert download_date(pdict, "Restaurants") == "unknown"


def test_download_date_missing_file(metadata_path):
    assert download_date(pdict, "Culture") == "unknown"
