
import os
# works locally and on Streamlit Community Cloud (no absolute path needed)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pandas                        as pd
from core import methods             as m1
from core import HelperTools         as ht

from config                          import pdict

from openai import OpenAI

from berlin_day_planner.chat_assistant.application.chat_assistant import (
    ChatAssistant,
)
from berlin_day_planner.chat_assistant.application.context_builder import (
    ContextBuilder,
)
from berlin_day_planner.chat_assistant.infrastructure.llm_client import (
    OpenAICompatibleLLMClient,
)

from berlin_day_planner.data_preparation.infrastructure.data_loader import (
    load_areas,
)
from berlin_day_planner.map_exploration.infrastructure.poi_repository import (
    PreparedSourcePoiRepository,
)
from berlin_day_planner.map_exploration.application.map_explorer import (
    MapExplorer,
)
from berlin_day_planner.data_preparation.application.data_preparator import (
    DataPreparator,
)

# -----------------------------------------------------------------------------

def load_areas_for_key(area_key):
    """Load the geographical areas required by Map Exploration."""

    if area_key == "PLZ":
        file = pdict["file_plz"]
    elif area_key == "Bezirk":
        file = pdict["file_dis"]
    else:
        raise ValueError("Unknown area key: " + area_key)

    return load_areas(
        file,
        area_key,
        data_dir=pdict["data_dir"],
        crs_geo=pdict["crs_geo"],
    )

def create_map_explorer():
    """Create the Map Exploration dependencies."""

    repository = PreparedSourcePoiRepository(
        prepare_source=DataPreparator(pdict).prepare_source,
        load_areas=load_areas_for_key,
        sources=pdict["sources"],
        data_dir=pdict["data_dir"],
    )

    category_columns = {
        label: config["subcat"]
        for label, config in pdict["sources"].items()
    }

    return MapExplorer(
        repository=repository,
        category_columns=category_columns,
    )

def create_chat_assistant(api_key, base_url):
    """Create and connect the Chat Assistant dependencies."""

    client = OpenAI(
        api_key=api_key,
        base_url=base_url or None,
        timeout=60,
    )

    llm_client = OpenAICompatibleLLMClient(client)

    return ChatAssistant(
        llm_client=llm_client,
        context_builder=ContextBuilder(),
    )
# -----------------------------------------------------------------------------
@ht.timer
def main():
    """Main: Generation of Streamlit App for visualizing OpenStreetMap data in Berlin"""

    # residents per PLZ; the OSM data is loaded inside the app, depending on the pull-down menus
    df_residents = pd.read_csv(
        pdict["data_dir"] / pdict["file_residents"],
        sep=",",
        decimal=".",
    )
    df_residents = m1.preprop_resid(df_residents)

    m1.make_streamlit_app(
    pdict,
    df_residents,
    chat_assistant_factory=create_chat_assistant,
    map_explorer=create_map_explorer(),
    )


if __name__ == "__main__":
    main()
