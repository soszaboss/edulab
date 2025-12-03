"""PayTech Transfer Model - Transferts d'argent vers mobile money pour utilisateurs Thinkific"""

import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class Transfer(Base):
    __tablename__ = "transfer"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # PayTech required fields (doivent venir avant les champs avec default)
    id_transfer: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    external_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    amount: Mapped[int]  # En XOF
    amount_xof: Mapped[int]  # Montant en XOF
    destination_number: Mapped[str] = mapped_column(String(20), index=True)
    service: Mapped[str] = mapped_column(String(100))  # "Orange Money Senegal", "Wave", etc.

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    state: Mapped[str] = mapped_column(String(50), default="pending", index=True)
    # pending, success, failed

    # Relations - Liens vers utilisateurs Thinkific et local (nullable)
    thinkific_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("thinkific_user.id"), index=True, default=None
    )
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), index=True, default=None)

    # Nullable fields
    token_transfer: Mapped[str | None] = mapped_column(String(100), index=True, default=None)
    service_name: Mapped[str | None] = mapped_column(String(100), default=None)
    service_items_id: Mapped[str | None] = mapped_column(String(100), default=None)
    fee_percent: Mapped[float | None] = mapped_column(default=None)
    callback_url: Mapped[str | None] = mapped_column(String(500), default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    validate_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    failed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    rejected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
