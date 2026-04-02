from abc import ABC, abstractmethod
from typing import Any

from apps.reporting.definitions.constants import ReportType
import polars as pl
from pydantic import BaseModel


class BaseTransformer(ABC):
    InputSchema: type[BaseModel]

    @classmethod
    @abstractmethod
    def report_type(cls) -> ReportType: ...

    @classmethod
    def validate(cls, data: list[dict[str, Any]]) -> None:
        for i, row in enumerate(data):
            try:
                cls.InputSchema.model_validate(row)
            except Exception as e:
                raise ValueError(f"Row {i}: {e}") from e

    @abstractmethod
    def transform(self, df: pl.DataFrame) -> pl.DataFrame: ...
