from abc import ABC, abstractmethod

from apps.reporting.definitions.constants import SourceFormat, SourceProvider
from apps.reporting.definitions.types import ReaderResult


class BaseReader[T](ABC):
    def __init__(self, source: T) -> None:
        self._source = source

    @classmethod
    @abstractmethod
    def provider(cls) -> SourceProvider: ...

    @classmethod
    @abstractmethod
    def format(cls) -> SourceFormat: ...

    @abstractmethod
    async def read(self) -> ReaderResult: ...
