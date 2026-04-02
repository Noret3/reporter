from enum import StrEnum

API_PREFIX = "v1"


class RouterPath(StrEnum):
    BATCHES = "batches"
    REPORTS = "reports"


class BatchEndpoint(StrEnum):
    ROOT = ""
    DETAIL = "/{batch_id}"


class ReportEndpoint(StrEnum):
    ROOT = ""
    RESULT = "/{report_id}/result"


class RouterTag(StrEnum):
    BATCHES = "batches"
    REPORTS = "reports"
