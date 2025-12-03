from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ...core.db.database import Base


class ThinkificWebhook(Base):
    """Thinkific webhook event log for audit trail"""

    __tablename__ = "thinkific_webhook"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Required fields
    event_type: Mapped[str] = mapped_column(String(100), index=True)
    # user.created, user.updated, enrollment.created, order.created, etc.
    payload: Mapped[str] = mapped_column(Text)  # Full JSON payload

    # Optional fields with defaults
    processed: Mapped[bool] = mapped_column(default=False, index=True)

    # Nullable fields
    resource_type: Mapped[str | None] = mapped_column(String(50), index=True, default=None)
    # user, enrollment, order, course, etc.
    resource_id: Mapped[int | None] = mapped_column(index=True, default=None)
    processing_error: Mapped[str | None] = mapped_column(Text, default=None)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Timestamps
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default_factory=lambda: datetime.now(UTC), index=True
    )
