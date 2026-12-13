# Queer Berlin in one Map: Berlin Bot - An Openstreetmap application for the Berlin area
Contributors: Joana Wardenga, Michael Schön, Philipp Meyer, Yesha Raval

Student project of students from BHT (Berliner Hochschule für Technik) 

Berlin Bot maps places across Berlin and includes a simple day planner for LGBTQ+ and cultural venues. Choose a starting location, then build your itinerary by selecting from the five closest unvisited places; distances are straight-line estimates.

# Deployed on Streamlit Community Cloud
We deployed a version here: https://berlin-bot-lgbtq-guide.streamlit.app/

# Get started
1. Create venv and install the requirements.
    ```bash
    python -m venv .venv
    source .venv/bin/activate   (Mac / Linux)
    pip install -r requirements.txt
    ```

2. To use the chatbot, either enter an API key in the sidebar or copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add a key for your chosen provider. Never commit your API key. The app also works without LLM access.

3. Run the streamlit app:
    ```bash
    streamlit run main.py
    ```

4. Select your LLM-Provider in the sidebar to the left under `Chat assistant (LLM settings)`

The chatbot answers questions about aggregated metrics, not individual venues.

## Building the PDF documentation

The PDF is generated from [docs/documentation.md](docs/documentation.md) with [Pandoc](https://pandoc.org/) and a LaTeX engine (XeLaTeX).

### With no local installation (Docker)
```bash
docker run --rm -v "$(pwd):/data" -w /data/docs pandoc/latex \
  documentation.md -o documentation.pdf \
  --pdf-engine=xelatex -V geometry:margin=2.5cm
```

### For mermaid diagrams like the class diagram
```bash
docker run --rm   -u "$(id -u):$(id -g)"   -v "$(pwd):/workspace"   -w /workspace   minlag/mermaid-cli   -i docs/diagrams/class_uml.md   -o docs/diagrams/class_uml.pdf
mv docs/diagrams/class_uml-1.pdf docs/diagrams/class_uml.pdf
```

# Files
- config.py        data sources and options of the pull-down menus
- download_osm.py  OSM download (Overpass via osmnx)
- main.py          entry point of the app
- core/methods.py  loading, spatial join, indicators, data quality, map, app, features
- datasets/        PLZ and Bezirk polygons, residents, (downloaded) OSM csv files

## Initial Domain-Driven Design (DDD) Structure

As part of the UML, TDD and DDD exercise, the project introduces an initial domain-oriented package structure. The goal is to gradually separate domain logic from application and infrastructure concerns while keeping the existing Streamlit application operational.

### Bounded Contexts

| Bounded Context | Responsibility |
|---|---|
| Data Preparation | OSM data acquisition, preparation and quality assessment. |
| Map Exploration | POI exploration, category filtering and geographical indicators. |
| Day Planning | Itinerary management and distance calculations. |
| Chat Assistant | User questions, contextual information and LLM interaction. |

These bounded contexts represent an initial proposal and may be refined as the domain model evolves.

### Project Structure

```text
berlin-bot-extension/
├── main.py
├── config.py
├── download_osm.py
├── core/
├── berlin_day_planner/
│   ├── data_preparation/
│   │   └── domain/
│   ├── map_exploration/
│   │   └── domain/
│   │       └── filters.py
│   ├── day_planning/
│   │   └── domain/
│   └── chat_assistant/
│       └── domain/
├── tests/
│   └── map_exploration/
│       └── domain/
│           └── test_filters.py
├── docs/
├── datasets/
├── requirements.txt
└── requirements-dev.txt
```

The existing application remains in place. The category selection and filtering functions have been moved from `core/methods.py` to `berlin_day_planner/map_exploration/domain/filters.py`.

The remaining domain packages provide an initial structure for future development.

### Running the Tests

Activate your virtual environment and install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run all tests from the project root:

```bash
python -m pytest -v
```

Eight unit tests cover category filtering, multi-valued attributes, missing values, missing columns and category selection.

All eight tests passed before and after the refactoring. The Streamlit application was also manually verified before and after the changes.

For further architectural details, see [Architecture Documentation](docs/architecture.md).
