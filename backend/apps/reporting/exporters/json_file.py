from apps.reporting.definitions.constants import ExportFormat
from apps.reporting.exporters.base import BaseExporter
import polars as pl
from utils.files import get_result_path


class JsonFileExporter(BaseExporter):
    def __init__(self) -> None:
        self._file_path = get_result_path(ExportFormat.JSON)

    @classmethod
    def export_format(cls) -> ExportFormat:
        return ExportFormat.JSON

    async def export(self, df: pl.DataFrame) -> str:
        df.write_json(self._file_path)
        return str(self._file_path)
