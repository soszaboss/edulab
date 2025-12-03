"""PayTech Webhook Model - Événements webhook PayTech"""

from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ...core.db.database import Base


class PaytechWebhook(Base):
    __tablename__ = "paytech_webhook"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Required fields
    type_event: Mapped[str] = mapped_column(String(100), index=True)
    # sale_complete, transfer_success, transfer_failed, refund_complete
    payload: Mapped[str] = mapped_column(Text)  # JSON complet
    api_key_sha256: Mapped[str] = mapped_column(String(64))
    api_secret_sha256: Mapped[str] = mapped_column(String(64))

    # Optional fields with defaults
    is_verified: Mapped[bool] = mapped_column(default=False, index=True)
    processed: Mapped[bool] = mapped_column(default=False, index=True)

    # Nullable fields
    processing_error: Mapped[str | None] = mapped_column(Text, default=None)
    payment_id: Mapped[int | None] = mapped_column(ForeignKey("payment.id"), index=True, default=None)
    transfer_id: Mapped[int | None] = mapped_column(ForeignKey("transfer.id"), index=True, default=None)

    # Timestamps
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
