from apps.reporting.definitions.constants import ReportType
from apps.reporting.transformers.base import BaseTransformer
import polars as pl


class ExpensiveTransformer(BaseTransformer):
    SALARY_THRESHOLD: int = 3500

    @classmethod
    def report_type(cls) -> ReportType:
        return ReportType.EXPENSIVE

    def transform(self, df: pl.DataFrame) -> pl.DataFrame:
        return df.filter(pl.col("Salary") > self.SALARY_THRESHOLD).select("Name", "Job")
