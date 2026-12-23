from berlin_day_planner.day_planning.application.ports import ExportFormat
from berlin_day_planner.day_planning.infrastructure.straight_line_estimator import (
    StraightLineEstimator,
)
from berlin_day_planner.day_planning.presentation import streamlit_view


def test_export_control_passes_selected_file_to_download(
    monkeypatch, day_plan_2_stops
) -> None:
    downloads = []

    def select_csv(*args, **kwargs):
        assert kwargs["options"] == [
            ExportFormat.PDF,
            ExportFormat.CSV,
            ExportFormat.EXCEL,
        ]
        assert kwargs["index"] == 0
        return ExportFormat.CSV

    def capture_download(*args, **kwargs):
        downloads.append(kwargs)

    monkeypatch.setattr(streamlit_view.st, "selectbox", select_csv)
    monkeypatch.setattr(streamlit_view.st, "download_button", capture_download)

    straight_estimator = StraightLineEstimator()
    streamlit_view._render_export(
        day_plan_2_stops,
        "test",
        streamlit_view._build_export_day_plan(straight_estimator),
    )

    assert downloads[0]["file_name"] == "day_plan.csv"
    assert downloads[0]["mime"] == "text/csv"
    assert downloads[0]["data"].startswith(b"\xef\xbb\xbf")
