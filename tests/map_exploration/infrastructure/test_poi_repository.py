"""Integration test: PoiRepository adapter on small fixture files in tests/data/map_exploration/."""

from pathlib import Path
import pandas as pd
import geopandas as gpd
import pytest
from config import pdict
from berlin_day_planner.data_preparation.application.data_preparator import DataPreparator
from berlin_day_planner.data_preparation.infrastructure.data_loader import load_areas
from berlin_day_planner.map_exploration.application.ports import SourceNotAvailableError
from berlin_day_planner.map_exploration.infrastructure.fake_poi_repository import sample_pois
from berlin_day_planner.map_exploration.infrastructure.poi_repository import PreparedSourcePoiRepository


DATA_DIR = Path(__file__).parents[2] / "data" / "map_exploration"


@pytest.fixture
def config() -> dict:
    return {
        **pdict,
        "data_dir": DATA_DIR,
        "file_plz": "plz.csv",
        "file_dis": "districts.csv",
        "sources": {
            "LGBTQ+ places": {"file": "pois.csv", "subcat": "kind"},
            "Culture": {"file": "missing.csv", "subcat": "kind"},
        },
    }


@pytest.fixture
def repository(config: dict) -> PreparedSourcePoiRepository:
    area_files = {"PLZ": config["file_plz"], "Bezirk": config["file_dis"]}

    def load_area(area_key: str):
        return load_areas(area_files[area_key], area_key,
                          data_dir=config["data_dir"], crs_geo=config["crs_geo"])

    return PreparedSourcePoiRepository(
        prepare_source=DataPreparator(config).prepare_source,
        load_areas=load_area,
        sources=config["sources"],
        data_dir=config["data_dir"],
    )


def test_get_pois_returns_dataframe_without_geometry(repository: PreparedSourcePoiRepository):
    pois = repository.get_pois("LGBTQ+ places")

    assert isinstance(pois, pd.DataFrame)
    assert not isinstance(pois, gpd.GeoDataFrame)
    assert "geometry" not in pois.columns


def test_get_pois_assigns_areas(repository: PreparedSourcePoiRepository):
    pois = repository.get_pois("LGBTQ+ places")

    assert len(pois.loc[pois["PLZ"] == 10999]) == 3
    assert pois.loc[pois["name"] == "Far away", "PLZ"].isna().all()


def test_get_pois_has_the_same_columns_as_the_fake(repository: PreparedSourcePoiRepository):
    pois = repository.get_pois("LGBTQ+ places")

    assert set(sample_pois().columns) <= set(pois.columns)


def test_get_pois_missing_file_raises(repository: PreparedSourcePoiRepository):
    with pytest.raises(SourceNotAvailableError):
        repository.get_pois("Culture")

def test_get_prepared_source_reuses_cached_result(repository):
    first = repository.get_prepared_source("LGBTQ+ places")
    second = repository.get_prepared_source("LGBTQ+ places")

    assert first is second
