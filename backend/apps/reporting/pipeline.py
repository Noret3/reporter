import json

from apps.reporting.definitions.constants import (
    ExportFormat,
    ReportType,
    SourceFormat,
    SourceProvider,
)
from apps.reporting.definitions.types import make_reader_key
from apps.reporting.registry import EXPORTERS, READERS, TRANSFORMERS
import polars as pl
from settings.logger import LOGGER
from utils.files import get_cache_path


async def process_source(
    source_provider: SourceProvider,
    source_format: SourceFormat | None,
    source: str | None,
    report_types: list[ReportType],
) -> str:
    reader_key = make_reader_key(source_provider, source_format)
    reader_cls = READERS.get(reader_key)
    if not reader_cls:
        raise NotImplementedError(
            f"Reader for {source_provider}:{source_format} is not implemented"
        )

    LOGGER.debug(
        "Reading source: provider=%s, format=%s", source_provider, source_format
    )

    reader = reader_cls(source)
    data = await reader.read()

    if not isinstance(data, pl.DataFrame):
        data = pl.DataFrame(data)

    if data.is_empty():
        raise ValueError("Source data is empty")

    rows = data.to_dicts()

    for report_type in report_types:
        transformer_cls = TRANSFORMERS.get(report_type)
        if not transformer_cls:
            raise NotImplementedError(
                f"Transformer for {report_type} is not implemented"
            )
        transformer_cls.validate(rows)

    cache_path = get_cache_path()
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)

    LOGGER.debug("Source cached at %s", cache_path)
    return str(cache_path)


async def process_report(
    cache_path: str,
    report_type: ReportType,
    export_format: ExportFormat,
) -> str | None:
    transformer_cls = TRANSFORMERS.get(report_type)
    if not transformer_cls:
        raise NotImplementedError(f"Transformer for {report_type} is not implemented")

    exporter_cls = EXPORTERS.get(export_format)
    if not exporter_cls:
        raise NotImplementedError(f"Exporter for {export_format} is not implemented")

    LOGGER.debug("Processing report: type=%s, export=%s", report_type, export_format)

    df = pl.read_json(cache_path)

    transformer = transformer_cls()
    result_df = transformer.transform(df)

    exporter = exporter_cls()
    result_path = await exporter.export(result_df)

    LOGGER.debug("Report exported to %s", result_path)
    return result_path
