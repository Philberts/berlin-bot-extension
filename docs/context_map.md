# Context Map

Boxes are bounded contexts (one package each under `berlin_day_planner/`), solid arrows mean "delivers data to",
dashed arrows point to external systems.

```mermaid
flowchart LR
    DP["data_preparation"]
    ME["map_exploration"]
    DY["day_planning"]
    CA["chat_assistant"]
    RS[("Routing service<br/>(external, planned)")]
    LLM[("LLM<br/>(external)")]

    DP -- "POIs, Quality Report" --> ME
    DP -- "POIs (LGBTQ+ and culture)" --> DY
    ME -- "MapSelection, POIs on the map" --> CA
    DY -- "DayPlan" --> CA
    DY -.-> RS
    CA -.-> LLM
```
