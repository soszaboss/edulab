"""PayTech Payment Model - Transactions de paiement entre utilisateurs Thinkific et PayTech"""

import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class Payment(Base):
    __tablename__ = "payment"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # PayTech required fields (doivent venir avant les champs avec default)
    token: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    ref_command: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    item_name: Mapped[str] = mapped_column(String(255))
    item_price: Mapped[int]  # En XOF (centimes)
    command_name: Mapped[str] = mapped_column(String(500))

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    currency: Mapped[str] = mapped_column(String(10), default="XOF")
    status: Mapped[str] = mapped_column(String(50), default="pending", index=True)
    # pending, completed, cancelled, failed, refunded
    env: Mapped[str] = mapped_column(String(10), default="prod")  # prod or test

    # Relations - Liens vers utilisateurs Thinkific et local (nullable)
    thinkific_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("thinkific_user.id"), index=True, default=None
    )
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), index=True, default=None)

    # Nullable fields
    target_payment: Mapped[str | None] = mapped_column(String(500), default=None)
    payment_method: Mapped[str | None] = mapped_column(String(100), default=None)
    redirect_url: Mapped[str | None] = mapped_column(String(500), default=None)
    success_url: Mapped[str | None] = mapped_column(String(500), default=None)
    cancel_url: Mapped[str | None] = mapped_column(String(500), default=None)
    client_phone: Mapped[str | None] = mapped_column(String(20), default=None)
    custom_field: Mapped[str | None] = mapped_column(String, default=None)  # JSON data

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
