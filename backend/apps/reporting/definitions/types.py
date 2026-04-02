from typing import Any

from apps.reporting.definitions.constants import SourceFormat, SourceProvider
import polars as pl

type ReaderResult = list[dict[str, Any]] | pl.DataFrame
type ReaderKey = tuple[SourceProvider, SourceFormat]


def make_reader_key(provider: SourceProvider, format_: SourceFormat) -> ReaderKey:
    return provider, format_
