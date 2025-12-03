import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class ThinkificEnrollment(Base):
    """Thinkific enrollment synchronized from Thinkific API"""

    __tablename__ = "thinkific_enrollment"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Thinkific required fields (MUST come before fields with defaults)
    thinkific_id: Mapped[int] = mapped_column(unique=True, index=True)
    thinkific_user_id: Mapped[int] = mapped_column(index=True)
    thinkific_course_id: Mapped[int] = mapped_column(index=True)
    user_email: Mapped[str] = mapped_column(String(255), index=True)
    course_name: Mapped[str] = mapped_column(String(255))

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    percentage_completed: Mapped[float] = mapped_column(default=0.0)
    completed: Mapped[bool] = mapped_column(default=False, index=True)
    expired: Mapped[bool] = mapped_column(default=False, index=True)
    is_free_trial: Mapped[bool] = mapped_column(default=False)

    # Nullable fields
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user.id"), index=True, default=None)
    user_name: Mapped[str | None] = mapped_column(String(200), default=None)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    expiry_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Sync timestamps
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
