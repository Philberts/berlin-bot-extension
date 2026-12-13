---
title: "From our OSM app to a model and a structure"
subtitle: "Queer Day Planner Berlin (Berlin Bot) | Advanced Software Engineering, Part II"
author: "Joana Wardenga, Michael Schön, Philipp Meyer, Yesha Raval"
date: "13.12.2026"
colorlinks: true
urlcolor: blue
linkcolor: black
---

Repository: [github.com/Philberts/berlin-bot-extension](https://github.com/Philberts/berlin-bot-extension)

# Step 1: Event Storming

Board: [Event Storming board on Figma](https://www.figma.com/board/ZPGXERLdNbBYJOKaI7jepP/Berlin-Bot-Extension?node-id=0-1&t=5fXSH0NwYfcfTMRE-1)
(the image below is high-resolution: zoom in to read the sticky notes)

The board reads from left to right in time. Colours: actor (light yellow), command (blue), event (orange),
policy (purple), external system (white), aggregate (yellow), read model (green), hotspot (red).
Events marked with a target symbol are planned (Step 2). The dashed lines are our four bounded contexts.

\begin{center}
\includegraphics[width=\textwidth]{event_storming.png}
\end{center}

\newpage

## Bounded contexts

| Context | Responsibility |
|---|---|
| data_preparation | Downloads the OSM data once, checks its quality and delivers the POIs to the other contexts. |
| map_exploration | Lets the user find places: choose a data source and category, see the POIs on the map and open their details. |
| day_planning | Builds a DayPlan: add, reorder and remove POIs, suggest the nearest POIs, calculate routes, export the plan. |
| chat_assistant | Answers questions about the current map and DayPlan with an external LLM. |

## Context map

Solid arrows mean "delivers data to", dashed arrows point to external systems.

![](diagrams/context_map.png){width=95%}

## Glossary

| Term | Meaning | Name in code (planned) |
|---|---|---|
| POI | A place from OSM with name, category and coordinates. | `POI` |
| DataSource | A downloaded and cleaned OSM dataset that the app loads. | `DataSource` |
| Quality Report | An overview of data problems such as duplicates or missing values. | `QualityReport` |
| Map Selection | The user's current choice of data source, area unit and category. | `MapSelection` |
| Indicator | The number of POIs in an area (the only indicator the app shows). | `calculate_indicator()` |
| Category | A kind of POI used to filter the map, e.g. bar or museum. | `filter_category()` |
| Chat Context | The summary of the current map and DayPlan that is sent to the LLM with each question. | `build_context()` |
| DayPlan | A user's list of POIs to visit in one day. | `DayPlan` |
| Nearest Neighbours | The POIs closest to a chosen POI. | `find_nearest_neighbors()` |
| Route | The path and distance between consecutive POIs of the DayPlan. | `Route` |

\newpage

# Step 2: Prioritized new functionalities

The candidates combine ideas from the Event Storming board with the team's brainstorming. Ratings are
relative estimates for this project, not measured values.

| Candidate functionality | User value | Effort | Decision |
|---|---|---|---|
| Route calculator: walking Routes between consecutive DayPlan POIs | High | High | **Selected (P1)** |
| Reorder or remove POIs from a DayPlan | High | Medium | **Selected (P2)** |
| Export the DayPlan (e.g. PDF or CSV) | Medium | Low | **Selected (P3)** |
| Personalized place recommendations | High | Medium | Alternative |
| Wheelchair-accessibility filter | Medium-High | Low-Medium | Alternative |
| Opening-hours filter | High | Medium | Alternative |
| Save and reopen itineraries | Medium | Medium-High | Alternative |
| Explain LGBTQ+ classifications and show data sources | High | Medium | Alternative |
| Smarter chatbot recommendations using selected filters | Medium-High | Medium-High | Alternative |

**Selected scope:** Route calculator, reordering/removing DayPlan POIs, and DayPlan export. These extensions
add practical value to the existing Day Planner.

Effort scale: *Low* = mostly self-contained, uses data the app already has. *Medium* = changes across the
DayPlan state, interface or dependent calculations. *High* = needs a new external service and its
integration into existing components.

## P1: Route calculator

> **As a user planning a DayPlan, I want to see the route and travel distance between consecutive POIs,
> so that I can understand how to travel between the places in my itinerary.**

**Why this one?** It makes the DayPlan useful for real navigation by showing walking routes instead of
straight-line distance.

Acceptance criteria: a route is calculated between consecutive POIs of the DayPlan; it follows a walking
path, not only a straight line; route and distance are shown, including on the map; routes are recalculated
when the DayPlan or its order changes.

## P2: Reorder and remove POIs from a DayPlan

> **As a user creating a DayPlan, I want to reorder or remove POIs from my itinerary, so that I can
> customise the order and contents of my journey.**

**Why this one?** It gives users control over their DayPlan, so they can adapt it to their own priorities
and timing.

Acceptance criteria: the user can change the order of POIs and remove a single POI; stop numbers update
after a change; the DayPlan display reflects changes immediately; distances and routes are refreshed.

## P3: Export DayPlan

> **As a user who has created a DayPlan, I want to export my itinerary in a downloadable format, so that I
> can access or share my planned journey outside the application.**

**Why this one?** Users can keep or share their DayPlan without keeping the app open.

Acceptance criteria: the current DayPlan can be exported in an available format (e.g. CSV or PDF); the file
contains the POIs in the current order with names, categories and route/distance details; the user can
download it.

\vspace{1.5cm}

# Step 3: Diagrams

## Use case diagram

![](diagrams/updated_uml.png){width=100%}

\newpage

## Class diagram

Target model (planned): the most important classes of our core. Today this logic exists as functions in
`core/methods.py`; the classes are introduced step by step during the restructuring.

![](diagrams/class_diagram.png){height=85%}

\newpage

## Sequence diagram: Route calculator (P1)

Scenario: the user adds a POI to the DayPlan; the walking route from the previous stop is calculated and
shown on the map. 

![](diagrams/sequence_diagram.png){width=100%}

\newpage

# Step 4: Restructure Repository

One package per bounded context under `berlin_day_planner/`, each with a `domain/` layer. The functions
`filter_category()`, `category_options()` and `_split_values()` were moved from `core/methods.py` to
`berlin_day_planner/map_exploration/domain/filters.py`; `core/methods.py` imports them, so the app keeps
running. The tests in `tests/` mirror the package structure.

## Updated Directory Structure

![](screenshots/tree.png){height=42%}

## Running tests

![](screenshots/tests.png){width=95%}

\newpage

## Changes in the Readme

![](screenshots/readme_changes.png){height=85%}

