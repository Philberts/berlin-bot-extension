import csv
import io

from openpyxl import load_workbook

from berlin_day_planner.day_planning.application.export_rows import HEADERS, StopRow
from berlin_day_planner.day_planning.infrastructure.exporters import (
    CsvExporter,
    ExcelExporter,
    PdfExporter,
)


def stop_rows() -> list[StopRow]:
    return [
        StopRow(1, "Café Einstein Stammhaus", "cafe", 52.5014, 13.3427, None, None),
        StopRow(2, "Tempelhofer Feld", "park", 52.4730, 13.4039, 4800, 104),  # 104 min
    ]


def test_csv_exporter_writes_headers_and_rows_with_utf8_bom() -> None:
    content = CsvExporter().export(stop_rows())

    assert content.startswith(b"\xef\xbb\xbf")
    text = content.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))

    assert tuple(rows[0]) == HEADERS
    assert rows[1] == [
        "1",
        "Café Einstein Stammhaus",
        "cafe",
        "52.5014",
        "13.3427",
        "",
        "",
    ]
    assert rows[2] == [
        "2",
        "Tempelhofer Feld",
        "park",
        "52.473",
        "13.4039",
        "4800",
        "104",
    ]


def test_excel_exporter_writes_day_plan_sheet() -> None:
    content = ExcelExporter().export(stop_rows())

    workbook = load_workbook(io.BytesIO(content), read_only=True)
    sheet = workbook["Day plan"]

    assert tuple(cell.value for cell in next(sheet.iter_rows())) == HEADERS
    assert tuple(cell.value for cell in list(sheet.iter_rows())[1]) == (
        1,
        "Café Einstein Stammhaus",
        "cafe",
        52.5014,
        13.3427,
        None,
        None,
    )
    assert tuple(cell.value for cell in list(sheet.iter_rows())[2]) == (
        2,
        "Tempelhofer Feld",
        "park",
        52.473,
        13.4039,
        4800,
        104,
    )


def test_pdf_exporter_returns_a_pdf_document_for_all_rows() -> None:
    content = PdfExporter().export(stop_rows())

    assert content.startswith(b"%PDF-")
    assert content.rstrip().endswith(b"%%EOF")
