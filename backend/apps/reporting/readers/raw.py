import json

from apps.reporting.definitions.constants import SourceFormat, SourceProvider
from apps.reporting.definitions.types import ReaderResult
from apps.reporting.readers.base import BaseReader


class RawReader(BaseReader[str]):
    @classmethod
    def provider(cls) -> SourceProvider:
        return SourceProvider.RAW

    @classmethod
    def format(cls) -> SourceFormat:
        return SourceFormat.JSON

    async def read(self) -> ReaderResult:
        return json.loads(self._source)
