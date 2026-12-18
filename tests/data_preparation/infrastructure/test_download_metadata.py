
import datetime
import json

import pytest

from berlin_day_planner.data_preparation.infrastructure.download_metadata import (
    write_info,
    download_date,
)


@pytest.fixture
def metadata_config(tmp_path):
    """Provide an isolated metadata configuration."""
    data_dir = tmp_path / "custom_data"
    data_dir.mkdir()

    return {
        "data_dir": data_dir,
        "file_info": "test_download_info.json",
    }


@pytest.fixture
def metadata_path(metadata_config):
    """Return the configured metadata file path."""
    return (
        metadata_config["data_dir"]
        / metadata_config["file_info"]
    )


def test_write_info_creates_metadata_file(
    metadata_config, metadata_path
):
    write_info(metadata_config, "Culture")

    assert metadata_path.exists()


def test_write_info_stores_download_date(
    metadata_config, metadata_path
):
    write_info(metadata_config, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Culture"] == datetime.date.today().isoformat()


def test_write_info_preserves_other_sources(
    metadata_config, metadata_path
):
    metadata_path.write_text(
        json.dumps({"Restaurants": "2026-01-01"}),
        encoding="utf-8",
    )

    write_info(metadata_config, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Restaurants"] == "2026-01-01"
    assert info["Culture"] == datetime.date.today().isoformat()


def test_write_info_updates_existing_source(
    metadata_config, metadata_path
):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8",
    )

    write_info(metadata_config, "Culture")

    info = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    assert info["Culture"] == datetime.date.today().isoformat()


def test_download_date_returns_stored_date(
    metadata_config, metadata_path
):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8",
    )

    assert download_date(
        metadata_config, "Culture"
    ) == "2026-01-01"


def test_download_date_unknown_source(
    metadata_config, metadata_path
):
    metadata_path.write_text(
        json.dumps({"Culture": "2026-01-01"}),
        encoding="utf-8",
    )

    assert download_date(
        metadata_config, "Restaurants"
    ) == "unknown"


def test_download_date_missing_file(metadata_config):
    assert download_date(
        metadata_config, "Culture"
    ) == "unknown"
