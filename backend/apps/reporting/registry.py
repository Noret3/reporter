from apps.reporting.definitions.constants import (
    ExportFormat,
    ReportType,
    SourceFormat,
    SourceProvider,
)
from apps.reporting.definitions.types import ReaderKey, make_reader_key
from apps.reporting.exporters.base import BaseExporter
from apps.reporting.exporters.json_file import JsonFileExporter
from apps.reporting.readers.base import BaseReader
from apps.reporting.readers.csv_file import CsvFileReader
from apps.reporting.readers.raw import RawReader
from apps.reporting.transformers.base import BaseTransformer
from apps.reporting.transformers.expensive import ExpensiveTransformer
from apps.reporting.transformers.young import YoungTransformer

READERS: dict[ReaderKey, type[BaseReader]] = {
    make_reader_key(SourceProvider.FILE, SourceFormat.CSV): CsvFileReader,
    make_reader_key(SourceProvider.RAW, SourceFormat.JSON): RawReader,
}

TRANSFORMERS: dict[ReportType, type[BaseTransformer]] = {
    ReportType.EXPENSIVE: ExpensiveTransformer,
    ReportType.YOUNG: YoungTransformer,
}

EXPORTERS: dict[ExportFormat, type[BaseExporter]] = {
    ExportFormat.JSON: JsonFileExporter,
}
