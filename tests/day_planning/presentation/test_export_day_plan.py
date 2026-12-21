from berlin_day_planner.day_planning.application.ports import ExportFormat
from berlin_day_planner.day_planning.presentation.streamlit_view import (
    _build_export_day_plan,
)


def test_streamlit_view_builds_working_exporters(day_plan_2_stops) -> None:
    export_day_plan = _build_export_day_plan()

    assert set(export_day_plan.available_formats) == set(ExportFormat)

    expected = {
        ExportFormat.CSV: ("day_plan.csv", "text/csv", b"\xef\xbb\xbf"),
        ExportFormat.EXCEL: (
            "day_plan.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            b"PK",
        ),
        ExportFormat.PDF: ("day_plan.pdf", "application/pdf", b"%PDF-"),
    }
    for fmt, (filename, media_type, signature) in expected.items():
        exported = export_day_plan.execute(day_plan_2_stops, fmt)

        assert exported.filename == filename
        assert exported.media_type == media_type
        assert exported.content.startswith(signature)
