from typing import BinaryIO

from apps.reporting.definitions.constants import SourceFormat, SourceProvider
from apps.reporting.definitions.types import ReaderResult
from apps.reporting.readers.base import BaseReader
import polars as pl


class CsvFileReader(BaseReader[BinaryIO]):
    @classmethod
    def provider(cls) -> SourceProvider:
        return SourceProvider.FILE

    @classmethod
    def format(cls) -> SourceFormat:
        return SourceFormat.CSV

    async def read(self) -> ReaderResult:
        return pl.read_csv(self._source)
