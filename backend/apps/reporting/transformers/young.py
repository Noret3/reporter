from apps.reporting.definitions.constants import ReportType
from apps.reporting.transformers.base import BaseTransformer
import polars as pl


class YoungTransformer(BaseTransformer):
    AGE_THRESHOLD: int = 30

    @classmethod
    def report_type(cls) -> ReportType:
        return ReportType.YOUNG

    def transform(self, df: pl.DataFrame) -> pl.DataFrame:
        return df.filter(pl.col("Age") <= self.AGE_THRESHOLD).select(
            "Name", "Age", "Job"
        )
