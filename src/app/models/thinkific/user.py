import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class ThinkificUser(Base):
    """Thinkific user synchronized from Thinkific API"""

    __tablename__ = "thinkific_user"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Thinkific required fields (MUST come before fields with defaults)
    thinkific_id: Mapped[int] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), index=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    sync_status: Mapped[str] = mapped_column(String(50), default="pending", index=True)

    # Link to local user (nullable)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), index=True, default=None)
    # pending, synced, error

    # Nullable fields
    full_name: Mapped[str | None] = mapped_column(String(200), default=None)
    company: Mapped[str | None] = mapped_column(String(255), default=None)
    bio: Mapped[str | None] = mapped_column(Text, default=None)
    headline: Mapped[str | None] = mapped_column(String(255), default=None)
    avatar_url: Mapped[str | None] = mapped_column(String(500), default=None)

    # Roles stored as JSON array string: ["affiliate", "student", "admin"]
    roles: Mapped[str | None] = mapped_column(Text, default=None)

    # Affiliate info
    affiliate_code: Mapped[str | None] = mapped_column(String(50), index=True, default=None)
    affiliate_commission: Mapped[int | None] = mapped_column(default=None)
    affiliate_commission_type: Mapped[str | None] = mapped_column(String(20), default=None)  # flat, percentage
    affiliate_payout_email: Mapped[str | None] = mapped_column(String(255), default=None)

    # External integration
    external_source: Mapped[str | None] = mapped_column(String(100), index=True, default=None)
    external_id: Mapped[str | None] = mapped_column(String(100), index=True, default=None)

    # Custom fields stored as JSON
    custom_profile_fields: Mapped[str | None] = mapped_column(Text, default=None)

    # Sync timestamps
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
