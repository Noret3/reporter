from apps.reporting.definitions.constants import ExportFormat, ReportStatus, ReportType
from db.base import Base, TimestampMixin
from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class Report(TimestampMixin, Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"))

    status: Mapped[ReportStatus] = mapped_column(
        Enum(ReportStatus),
        default=ReportStatus.PENDING,
    )
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    report_type: Mapped[ReportType] = mapped_column(Enum(ReportType))
    export_format: Mapped[ExportFormat] = mapped_column(Enum(ExportFormat))

    result_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
