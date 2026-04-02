from abc import ABC, abstractmethod

from apps.reporting.definitions.constants import ReportType
import polars as pl


class BaseTransformer(ABC):
    @classmethod
    @abstractmethod
    def report_type(cls) -> ReportType: ...

    @abstractmethod
    def transform(self, df: pl.DataFrame) -> pl.DataFrame: ...
