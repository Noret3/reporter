from apps.reporting.definitions.constants import (
    BatchStatus,
    SourceFormat,
    SourceProvider,
)
from db.base import Base, TimestampMixin
from sqlalchemy import Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class Batch(TimestampMixin, Base):
    __tablename__ = "batches"

    id: Mapped[int] = mapped_column(primary_key=True)
    status: Mapped[BatchStatus] = mapped_column(
        Enum(BatchStatus),
        default=BatchStatus.PENDING,
    )
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    source_provider: Mapped[SourceProvider] = mapped_column(Enum(SourceProvider))
    source_format: Mapped[SourceFormat | None] = mapped_column(
        Enum(SourceFormat),
        nullable=True,
    )
    source: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    source_cache_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
