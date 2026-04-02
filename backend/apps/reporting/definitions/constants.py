from enum import StrEnum
from functools import cache


class ReportType(StrEnum):
    TOTAL = "TOTAL"
    YOUNG = "YOUNG"
    EXPENSIVE = "EXPENSIVE"


class SourceProvider(StrEnum):
    FILE = "file"
    RAW = "raw"
    DB = "db"
    API = "api"


class SourceFormat(StrEnum):
    CSV = "csv"
    JSON = "json"

    @staticmethod
    @cache
    def allowed_extensions() -> frozenset[str]:
        return frozenset(fmt.value for fmt in SourceFormat)


class ExportFormat(StrEnum):
    CSV = "csv"
    JSON = "json"


class BatchStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ReportStatus(StrEnum):
    PENDING = "pending"
    TRANSFORMING = "transforming"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    FAILED = "failed"
