from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from berlin_day_planner.day_planning.application.export_rows import StopRow, build_rows
from berlin_day_planner.day_planning.domain.day_plan import DayPlan
from berlin_day_planner.day_planning.domain.travel import TravelEstimator

_MEDIA_TYPES = {
    "csv": "text/csv",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
}


class ExportFormat(Enum):
    CSV = "csv"
    EXCEL = "xlsx"
    PDF = "pdf"

    @property
    def extension(self) -> str:
        return self.value

    @property
    def media_type(self) -> str:
        return _MEDIA_TYPES[self.value]


class DayPlanExporter(Protocol):
    """Port: turns prepared rows into the bytes of one file format."""

    def export(self, rows: Sequence[StopRow]) -> bytes: ...


@dataclass(frozen=True, slots=True)
class ExportedFile:
    content: bytes
    filename: str
    media_type: str


class ExportDayPlan:
    """Use case: pick the exporter for the requested format and run it."""

    def __init__(
        self,
        exporters: Mapping[ExportFormat, DayPlanExporter],
        estimator: TravelEstimator,
    ) -> None:
        self._exporters = dict(exporters)
        self.estimator = estimator

    @property
    def available_formats(self) -> list[ExportFormat]:
        return list(self._exporters)

    def execute(self, plan: DayPlan, fmt: ExportFormat) -> ExportedFile:
        if not plan.stops:
            raise ValueError("Cannot export an empty day plan")
        exporter = self._exporters.get(fmt)
        if exporter is None:
            raise ValueError(f"No exporter registered for format: {fmt.value}")
        if self.estimator is None:
            raise ValueError(
                "No TravelEstimator for time and distance calcualtion registered"
            )
        content = exporter.export(build_rows(plan, self.estimator))
        return ExportedFile(content, f"day_plan.{fmt.extension}", fmt.media_type)
