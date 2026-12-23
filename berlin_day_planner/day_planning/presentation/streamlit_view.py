"""
Streamlit presentation for day planning.

This module provides the user interface for building and editing a day plan:
- Display the stops currently stored in the DayPlan, including the distance
  from the previous stop (taken from ``day_plan_table(day_plan)``).
- Add a stop by searching for POIs in the current selection.
- Add a stop from the starred suggestions nearest to the last stop of the plan,
  shown directly below the stop list.
- Configure how many nearest neighbors are suggested, with five as the default
  (the default comes from DEFAULT_N in
  ``day_planning.application.get_nearest_neighbors.py``).
- Remove individual stops from the plan (bin symbol to the most right).
- Reorder stops using drag-and-drop controls (2 lines symbol to the left).
  Keyboard users can focus the handle and press the arrow up/down keys.
- Export the day plan as CSV, Excel, or PDF.

The UI operates on the DayPlan domain object,
reordering, removal, and table-generation methods. It should not implement
domain rules itself.

Streamlit has no native drag-and-drop list. The stop list is therefore a small
bidirectional Streamlit component (plain HTML/JS, no extra dependency). It is
written to a temporary folder on first use, because Streamlit components must
be served from a directory.

Usage (the caller owns wiring and the DayPlan lifetime)::

    day_plan = get_session_day_plan()          # survives Streamlit reruns
    table = render_day_planner(day_plan, exploration_result)

This is currently the only module in the day-planning context that imports
Streamlit.
"""

from __future__ import annotations

import re
import tempfile
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from berlin_day_planner.data_preparation.domain.poi import POI
from berlin_day_planner.day_planning.application.get_nearest_neighbors import (
    DEFAULT_N,
    get_nearest_neighbors,
)
from berlin_day_planner.day_planning.application.ports import (
    ExportDayPlan,
    ExportFormat,
)
from berlin_day_planner.day_planning.application.search_places import search_places
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.travel import (
    TravelEstimator,
)
from berlin_day_planner.day_planning.infrastructure.exporters import (
    CsvExporter,
    ExcelExporter,
    PdfExporter,
)
from berlin_day_planner.day_planning.presentation.day_plan_table import day_plan_table

if TYPE_CHECKING:
    from berlin_day_planner.map_exploration.application.map_explorer import (
        ExplorationResult,
    )

DEFAULT_KEY_PREFIX = "day_plan"
MAX_SEARCH_RESULTS = 25

# --------------------------------------------------------------------------- #
# Stop list component (HTML/JS)
#
# Protocol: the component receives {items: [{title, subtitle}]} and sends back
# one event at a time:
#   {"type": "reorder", "from_index": int, "to_index": int, "event_id": str}
#   {"type": "remove",  "index": int,                       "event_id": str}
# Streamlit keeps returning the last value on every rerun, so each event has a
# unique event_id and the Python side processes every id only once.
# All text is inserted with textContent (POI names come from OSM, so they are
# never interpreted as HTML).
# --------------------------------------------------------------------------- #
_STOP_LIST_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  :root { --text: #31333f; --surface: #f0f2f6; --primary: #ff4b4b; }
  html, body { margin: 0; padding: 0; background: transparent; }
  body { font-family: "Source Sans Pro", sans-serif; font-size: 16px; color: var(--text); }
  #list { padding: 4px 2px 2px 2px; }
  .row {
    display: flex; align-items: center; gap: 10px; box-sizing: border-box;
    padding: 6px 10px; margin: 0 0 6px 0; border-radius: 8px;
    border: 1px solid rgba(128, 128, 128, 0.35); background: var(--surface);
  }
  .row.dragging { opacity: 0.5; }
  .row.drop-before { box-shadow: 0 -3px 0 0 var(--primary); }
  .row.drop-after { box-shadow: 0 3px 0 0 var(--primary); }
  .handle {
    flex: none; cursor: grab; touch-action: none; user-select: none;
    padding: 8px 6px; border-radius: 4px; opacity: 0.7;
  }
  .handle:hover, .handle:focus-visible { opacity: 1; }
  .handle:focus-visible, .bin:focus-visible { outline: 2px solid var(--primary); }
  .handle::before {              /* the "2 lines" drag symbol */
    content: ""; display: block; width: 16px; height: 5px;
    border-top: 2px solid currentColor; border-bottom: 2px solid currentColor;
  }
  .num { flex: none; min-width: 1.4em; text-align: right; opacity: 0.7; font-variant-numeric: tabular-nums; }
  .text { flex: 1; min-width: 0; }
  .title { font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .subtitle { font-size: 0.8em; opacity: 0.7; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .bin {
    flex: none; border: none; background: transparent; color: inherit;
    cursor: pointer; font-size: 18px; line-height: 1; padding: 6px; border-radius: 4px;
  }
  .bin:hover { background: rgba(255, 75, 75, 0.18); }
</style>
</head>
<body>
<div id="list" role="list"></div>
<script>
(function () {
  "use strict";
  var listEl = document.getElementById("list");
  var tag = Math.random().toString(36).slice(2, 10);
  var counter = 0;
  var rows = [];
  var drag = null;

  function post(type, data) {
    var msg = { isStreamlitMessage: true, type: type };
    for (var key in data) { msg[key] = data[key]; }
    window.parent.postMessage(msg, "*");
  }

  function emit(payload) {
    counter += 1;
    payload.event_id = tag + "-" + counter;
    post("streamlit:setComponentValue", { value: payload, dataType: "json" });
  }

  function resize() {
    post("streamlit:setFrameHeight", { height: Math.ceil(listEl.offsetHeight) + 4 });
  }

  // The stop that ends up at the position under the pointer takes that slot.
  function indexAt(y) {
    for (var i = 0; i < rows.length; i++) {
      if (y < rows[i].getBoundingClientRect().bottom) { return i; }
    }
    return rows.length - 1;
  }

  function clearMarks() {
    rows.forEach(function (row) { row.classList.remove("dragging", "drop-before", "drop-after"); });
  }

  function markTarget() {
    rows.forEach(function (row) { row.classList.remove("drop-before", "drop-after"); });
    if (drag && drag.to !== drag.from) {
      rows[drag.to].classList.add(drag.to > drag.from ? "drop-after" : "drop-before");
    }
  }

  function startDrag(event, index, handle) {
    if (event.button !== undefined && event.button !== 0) { return; }
    event.preventDefault();
    drag = { from: index, to: index };
    rows[index].classList.add("dragging");
    try { handle.setPointerCapture(event.pointerId); } catch (err) { /* not supported */ }
  }

  function moveDrag(event) {
    if (!drag) { return; }
    var to = indexAt(event.clientY);
    if (to !== drag.to) { drag.to = to; markTarget(); }
  }

  function endDrag(event) {
    if (!drag) { return; }
    var from = drag.from;
    var to = indexAt(event.clientY);
    drag = null;
    clearMarks();
    if (to !== from) { emit({ type: "reorder", from_index: from, to_index: to }); }
  }

  function cancelDrag() {
    drag = null;
    clearMarks();
  }

  function buildRow(item, index, count) {
    var row = document.createElement("div");
    row.className = "row";
    row.setAttribute("role", "listitem");

    var handle = document.createElement("span");
    handle.className = "handle";
    handle.tabIndex = 0;
    handle.setAttribute("role", "button");
    handle.setAttribute("aria-label",
      "Move stop " + (index + 1) + ": " + item.title + ". Drag, or use the arrow up and down keys.");
    handle.addEventListener("pointerdown", function (e) { startDrag(e, index, handle); });
    handle.addEventListener("pointermove", moveDrag);
    handle.addEventListener("pointerup", endDrag);
    handle.addEventListener("pointercancel", cancelDrag);
    handle.addEventListener("lostpointercapture", cancelDrag);
    handle.addEventListener("keydown", function (e) {
      if (e.key === "ArrowUp" && index > 0) {
        e.preventDefault();
        emit({ type: "reorder", from_index: index, to_index: index - 1 });
      } else if (e.key === "ArrowDown" && index < count - 1) {
        e.preventDefault();
        emit({ type: "reorder", from_index: index, to_index: index + 1 });
      }
    });

    var num = document.createElement("span");
    num.className = "num";
    num.textContent = String(index + 1) + ".";

    var text = document.createElement("div");
    text.className = "text";
    var title = document.createElement("div");
    title.className = "title";
    title.textContent = item.title;
    title.title = item.title;
    var subtitle = document.createElement("div");
    subtitle.className = "subtitle";
    subtitle.textContent = item.subtitle || "";
    text.appendChild(title);
    text.appendChild(subtitle);

    var bin = document.createElement("button");
    bin.type = "button";
    bin.className = "bin";
    bin.textContent = "\\uD83D\\uDDD1\\uFE0F";
    bin.title = "Remove stop";
    bin.setAttribute("aria-label", "Remove stop " + (index + 1) + ": " + item.title);
    bin.addEventListener("click", function () { emit({ type: "remove", index: index }); });

    row.appendChild(handle);
    row.appendChild(num);
    row.appendChild(text);
    row.appendChild(bin);
    return row;
  }

  function render(items) {
    drag = null;
    listEl.textContent = "";
    rows = items.map(function (item, index) { return buildRow(item, index, items.length); });
    rows.forEach(function (row) { listEl.appendChild(row); });
  }

  function applyTheme(theme) {
    if (!theme) { return; }
    var style = document.documentElement.style;
    if (theme.textColor) { style.setProperty("--text", theme.textColor); }
    if (theme.secondaryBackgroundColor) { style.setProperty("--surface", theme.secondaryBackgroundColor); }
    if (theme.primaryColor) { style.setProperty("--primary", theme.primaryColor); }
    if (theme.font) { document.body.style.fontFamily = theme.font; }
  }

  window.addEventListener("message", function (event) {
    var data = event.data;
    if (!data || data.type !== "streamlit:render") { return; }
    applyTheme(data.theme);
    render((data.args && data.args.items) || []);
    resize();
  });

  post("streamlit:componentReady", { apiVersion: 1 });
})();
</script>
</body>
</html>
"""  # noqa: E501


@cache
def _stop_list_component():
    """Declare stop list component once per process - lazy, no import side effects"""
    directory = Path(tempfile.mkdtemp(prefix="day_plan_stop_list_"))
    (directory / "index.html").write_text(_STOP_LIST_HTML, encoding="utf-8")
    return components.declare_component("day_plan_stop_list", path=str(directory))


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def get_session_day_plan(key: str = DEFAULT_KEY_PREFIX) -> DayPlan:
    """Returns the DayPlan of this browser session; creates it on first use."""
    if key not in st.session_state:
        st.session_state[key] = DayPlan()
    return st.session_state[key]


def _key(prefix: str, name: str) -> str:
    return f"{prefix}_{name}"


def _flash_error(prefix: str, message: str) -> None:
    """Stores an error to show on the next run (callbacks cannot draw elements)."""
    st.session_state[_key(prefix, "flash_error")] = message


def _format_distance(metres: float) -> str:
    if metres >= 1000:
        return f"{metres / 1000:.1f} km"
    return f"{metres:.0f} m"


def _poi_from_row(row: pd.Series) -> POI:
    """Builds a POI from one row of the exploration result (same fields as  domain)."""
    # TODO: Move the missing-name fallback to a constant in data_preparation.domain.poi.
    return POI(
        osm_type=str(row["osm_type"]),
        osm_id=str(row["osm_id"]),
        name="Unnamed place" if pd.isna(row["name"]) else str(row["name"]),
        kind="" if pd.isna(row["kind"]) else str(row["kind"]),
        lat=float(row["lat"]),
        lon=float(row["lon"]),
    )


def _stop_items(
    day_plan: DayPlan, travel_estimator: TravelEstimator
) -> list[dict[str, str]]:
    """Rows for the stop list component, based on day_plan_table()."""
    items = []
    for row in day_plan_table(day_plan, travel_estimator).itertuples(index=False):
        parts = [str(row.kind)]
        if not pd.isna(row.distance_from_previous_m):  # type:ignore
            parts.append(
                f"{_format_distance(row.distance_from_previous_m)} from previous stop"  # type:ignore
            )
        items.append({"title": str(row.name), "subtitle": " · ".join(parts)})
    return items


def _move_stop(day_plan: DayPlan, from_index: int, to_index: int) -> None:
    """Move the stop at from_index to to_index."""
    day_plan.reorder(from_index, to_index)


def _apply_stop_list_event(
    day_plan: DayPlan, event: Any, prefix: str
) -> tuple[bool, str | None]:
    """
    Applies the last event of the stop list component to the plan.

    Returns (plan_changed, error_message). Every event is processed once, the
    component keeps returning its last value on later reruns.
    """
    if not isinstance(event, dict):
        return False, None
    event_id = event.get("event_id")
    seen_key = _key(prefix, "last_event_id")
    if event_id is None or event_id == st.session_state.get(seen_key):
        return False, None
    st.session_state[seen_key] = event_id

    try:
        if event.get("type") == "remove":
            day_plan.remove(event["index"])
        elif event.get("type") == "reorder":
            _move_stop(day_plan, event["from_index"], event["to_index"])
        else:
            return False, None
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        return False, f"Could not update the plan: {exc}"
    return True, None


def _escape_md(text: str) -> str:
    return re.sub(r"([\\`*_\[\]<>#~$:|])", r"\\\1", text)


# --------------------------------------------------------------------------- #
# Callbacks (run before the script reruns, so the plan is current when drawn)
# --------------------------------------------------------------------------- #
def _add_stop(day_plan: DayPlan, poi: POI, prefix: str) -> None:
    try:
        day_plan.add(poi)
    except TypeError as exc:
        _flash_error(prefix, f"Could not add the stop: {exc}")
        return


def _add_search_result(
    day_plan: DayPlan, matches: pd.DataFrame, place_id: object, prefix: str
) -> None:
    rows = matches.loc[matches["place_id"] == place_id]
    if rows.empty:
        _flash_error(prefix, "The chosen place is no longer in the search results.")
        return
    try:
        poi = _poi_from_row(rows.iloc[0])
    except (KeyError, TypeError, ValueError) as exc:
        _flash_error(prefix, f"Could not add this place: {exc}")
        return
    _add_stop(day_plan, poi, prefix)


# --------------------------------------------------------------------------- #
# Sections
# --------------------------------------------------------------------------- #
def _render_stops(
    day_plan: DayPlan, travel_estimator: TravelEstimator, prefix: str
) -> None:
    if not day_plan.stops:
        st.info("Your plan is empty. Add a first stop below.")
        return

    event = _stop_list_component()(
        items=_stop_items(day_plan, travel_estimator),
        key=_key(prefix, "stop_list"),
        default=None,
    )
    changed, error = _apply_stop_list_event(day_plan, event, prefix)
    if error:
        st.error(error)
    if changed:
        st.rerun()


def _render_plan_controls(
    day_plan: DayPlan, prefix: str, *, show_suggestion_count: bool
) -> int:
    if not day_plan.stops:
        return DEFAULT_N

    heading, clear_action, suggestion_count = st.columns(
        [5, 1.4, 1], vertical_alignment="bottom"
    )
    with heading:
        st.markdown("**Your stops**")
    with clear_action:
        st.button(
            "Clear plan",
            key=_key(prefix, "clear_plan"),
            on_click=day_plan.clear_plan,
        )
    if show_suggestion_count:
        with suggestion_count:
            return int(
                st.number_input(
                    "Suggestions",
                    min_value=1,
                    value=DEFAULT_N,
                    step=1,
                    key=_key(prefix, "n_neighbors"),
                    help="Number of nearby places to show.",
                )
            )
    return DEFAULT_N


def _render_search(day_plan: DayPlan, places: pd.DataFrame, prefix: str) -> None:
    query = st.text_input(
        "Search places by name or kind",
        key=_key(prefix, "search_query"),
        placeholder="e.g. museum",
        type="search",
        live=True,
    ).strip()
    if not query:
        st.caption(
            "Type part of a name or kind to find places in the current selection."
        )
        return

    matches, total = search_places(places, query, max_results=MAX_SEARCH_RESULTS)
    if matches.empty:
        st.info(f"No place matches '{query}'.")
        return
    if total > len(matches):
        st.caption(
            f"""Showing {len(matches)} of {total} matches. 
            Refine your search to narrow it down."""
        )

    with st.container(border=True, gap=None):
        for place_id, name, kind in zip(
            matches["place_id"], matches["name"], matches["kind"], strict=True
        ):
            label = "Unnamed place" if pd.isna(name) else _escape_md(str(name))
            if not pd.isna(kind) and str(kind):
                label += f"  :gray[{_escape_md(str(kind))}]"

            if st.button(
                label,
                key=_key(prefix, f"add_search_{place_id}"),
                icon=":material/add:",
                type="tertiary",
                on_click=_add_search_result,
                args=(day_plan, matches, place_id, prefix),
            ):
                st.rerun()  # only needed if you use @st.fragment


def _render_suggestions(
    day_plan: DayPlan,
    selection: ExplorationResult,
    prefix: str,
    travel_estimator: TravelEstimator,
    n_neighbors: int,
) -> None:
    """Shows clickable suggestions near the last stop."""
    stops = day_plan.stops
    if not stops:
        return
    reference = stops[-1]

    try:
        neighbours = get_nearest_neighbors(
            reference, selection, n_neighbors=n_neighbors
        )
    except ValueError as exc:
        st.warning(f"Could not compute suggestions: {exc}")
        return
    if not neighbours:
        st.info("There are no other places in the current selection.")
        return

    for i, poi in enumerate(neighbours):
        distance = _format_distance(travel_estimator(reference, poi).distance_m)
        in_plan = " · already in plan" if poi in stops else ""
        st.button(
            f"⭐ {poi.name} ({poi.kind}) — {distance}{in_plan}",
            key=_key(prefix, f"suggestion_{reference.place_id}_{i}"),
            on_click=_add_stop,
            args=(day_plan, poi, prefix),
        )


def _build_export_day_plan(travel_estimator: TravelEstimator) -> ExportDayPlan:
    return ExportDayPlan(
        {
            ExportFormat.PDF: PdfExporter(),
            ExportFormat.CSV: CsvExporter(),
            ExportFormat.EXCEL: ExcelExporter(),
        },
        travel_estimator,
    )


def _render_export(
    day_plan: DayPlan, prefix: str, export_day_plan: ExportDayPlan
) -> None:
    labels = {
        ExportFormat.CSV: "CSV",
        ExportFormat.EXCEL: "Excel",
        ExportFormat.PDF: "PDF",
    }
    fmt = st.selectbox(
        "Export format",
        options=export_day_plan.available_formats,
        format_func=labels.__getitem__,
        index=0,
        key=_key(prefix, "export_format"),
        disabled=not day_plan.stops,
    )
    if not day_plan.stops:
        st.download_button(
            "Download day plan",
            data=b"",
            file_name="day_plan",
            key=_key(prefix, "download"),
            disabled=True,
        )
        return

    exported_file = export_day_plan.execute(day_plan, fmt)
    st.download_button(
        "Download day plan",
        data=exported_file.content,
        file_name=exported_file.filename,
        mime=exported_file.media_type,
        key=_key(prefix, "download"),
    )


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #
def render_day_planner(
    day_plan: DayPlan,
    exploration_result: ExplorationResult,
    *,
    travel_estimator: TravelEstimator,
    key_prefix: str = DEFAULT_KEY_PREFIX,
    export_day_plan: ExportDayPlan | None = None,
) -> pd.DataFrame:
    """
    Renders the day planner and returns the current plan as a table.

    ``day_plan`` must be the same object on every rerun (see
    ``get_session_day_plan``). ``exploration_result`` is the current POI
    selection, in which places are searched and neighbors are looked up.
    Use a distinct ``key_prefix`` if the view is rendered more than once.

    The returned table (``day_plan_table``) is read after all edits of
    this run, so a consumer such as the chat assistant sees the latest plan.
    """
    st.subheader("Plan your day")

    flash = st.session_state.pop(_key(key_prefix, "flash_error"), None)
    if flash:
        st.error(flash)

    places = exploration_result.pois
    has_places = places is not None and len(places) > 0
    n_neighbors = _render_plan_controls(
        day_plan, key_prefix, show_suggestion_count=has_places
    )
    if has_places and day_plan.stops:
        plan_column, suggestions_column = st.columns([2, 1])
        with plan_column:
            _render_stops(day_plan, travel_estimator, key_prefix)
        with suggestions_column:
            _render_suggestions(
                day_plan,
                exploration_result,
                key_prefix,
                travel_estimator,
                n_neighbors,
            )
    else:
        _render_stops(day_plan, travel_estimator, key_prefix)

    st.markdown("**Add a stop**")
    if has_places:
        _render_search(day_plan, places, key_prefix)
    else:
        st.info("The current selection contains no places to add.")

    if export_day_plan is None:
        export_day_plan = _build_export_day_plan(travel_estimator)

    _render_export(day_plan, key_prefix, export_day_plan)

    return day_plan_table(day_plan, travel_estimator)
