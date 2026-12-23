"""Adapters implementing the DayPlanExporter port.

The port is a Protocol defined in application/ports.py. It turns prepared
StopRow objects into the bytes of one file format. This module provides an
adapter for each supported file type: CSV, XLSX and PDF.
"""

import csv
import io
from collections.abc import Sequence

from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from berlin_day_planner.day_planning.application.export_rows import HEADERS, StopRow


class CsvExporter:
    """Export the stops of a day plan as a CSV file."""

    def export(self, rows: Sequence[StopRow]) -> bytes:
        """Return the rows as CSV data with a header line.

        The data is encoded as UTF-8 with a byte order mark (BOM), so that
        Excel displays umlauts correctly.

        Args:
            rows: The stops of the plan, in the order they should appear.

        Returns:
            The content of the CSV file.
        """
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(HEADERS)
        writer.writerows(row.as_tuple() for row in rows)
        # utf-8-sig adds a BOM so Excel shows umlauts correctly
        return buffer.getvalue().encode("utf-8-sig")


class ExcelExporter:
    """Export the stops of a day plan as an XLSX workbook."""

    def export(self, rows: Sequence[StopRow]) -> bytes:
        """Return the rows as a workbook with a single "Day plan" sheet.

        Args:
            rows: The stops of the plan, in the order they should appear.

        Returns:
            The content of the XLSX file.

        Raises:
            RuntimeError: If the new workbook has no active sheet.
        """
        workbook = Workbook()
        sheet = workbook.active
        if sheet is None:
            raise RuntimeError("Workbook sheet is None")
        sheet.title = "Day plan"
        sheet.append(HEADERS)
        for row in rows:
            sheet.append(row.as_tuple())
        buffer = io.BytesIO()
        workbook.save(buffer)
        return buffer.getvalue()


class PdfExporter:
    """Export the stops of a day plan as a PDF table.

    Unlike the CSV and XLSX exporters, the PDF does not use HEADERS. It only
    shows the stop number, place name, distance, and travel time from the
    previous stop.
    """

    def export(self, rows: Sequence[StopRow]) -> bytes:
        """Return the rows as a titled A4 PDF document.

        The table header is repeated on every page. Missing distance and travel
        time, such as for the first stop, are shown as "-".

        Args:
            rows: The stops of the plan, in the order they should appear.

        Returns:
            The content of the PDF file.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, title="Berlin day plan")
        data = [
            [
                "Stop",
                "Name",
                "Distance from previous",
                "Travel time from previous",
            ]
        ]
        for row in rows:
            distance = (
                "-"
                if row.distance_from_previous_m is None
                else f"{row.distance_from_previous_m} m"
            )
            travel_time = (
                "-"
                if row.travel_time_from_previous_min is None
                else f"{row.travel_time_from_previous_min} min"
            )
            data.append([str(row.stop), row.name, distance, travel_time])
        table = Table(data, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ]
            )
        )
        styles = getSampleStyleSheet()
        doc.build([Paragraph("Berlin day plan", styles["Title"]), Spacer(1, 12), table])
        return buffer.getvalue()
