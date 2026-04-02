from abc import ABC, abstractmethod

from apps.reporting.definitions.constants import ExportFormat
import polars as pl


class BaseExporter(ABC):
    @classmethod
    @abstractmethod
    def export_format(cls) -> ExportFormat: ...

    @abstractmethod
    async def export(self, df: pl.DataFrame) -> str | None: ...
