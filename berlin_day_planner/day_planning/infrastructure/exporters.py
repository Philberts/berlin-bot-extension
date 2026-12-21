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
    def export(self, rows: Sequence[StopRow]) -> bytes:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(HEADERS)
        writer.writerows(row.as_tuple() for row in rows)
        # utf-8-sig adds a BOM so Excel shows umlauts correctly
        return buffer.getvalue().encode("utf-8-sig")


class ExcelExporter:
    def export(self, rows: Sequence[StopRow]) -> bytes:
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
    """Numbered stops, place name and distance from the previous stop."""

    def export(self, rows: Sequence[StopRow]) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, title="Berlin day plan")
        data = [["Stop", "Name", "Distance from previous"]]
        for row in rows:
            distance = (
                "-"
                if row.distance_from_previous_m is None
                else f"{row.distance_from_previous_m} m"
            )
            data.append([str(row.stop), row.name, distance])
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
