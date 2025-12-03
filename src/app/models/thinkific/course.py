import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class ThinkificCourse(Base):
    """Thinkific course synchronized from Thinkific API"""

    __tablename__ = "thinkific_course"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Thinkific required fields
    thinkific_id: Mapped[int] = mapped_column(unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    reviews_enabled: Mapped[bool] = mapped_column(default=False)

    # Nullable fields - Course structure
    thinkific_instructor_id: Mapped[int | None] = mapped_column(index=True, default=None)
    thinkific_product_id: Mapped[int | None] = mapped_column(index=True, default=None)

    # Nullable fields - Content
    subtitle: Mapped[str | None] = mapped_column(String(500), default=None)
    description: Mapped[str | None] = mapped_column(Text, default=None)
    course_card_text: Mapped[str | None] = mapped_column(Text, default=None)

    # Nullable fields - Images
    banner_image_url: Mapped[str | None] = mapped_column(String(500), default=None)
    course_card_image_url: Mapped[str | None] = mapped_column(String(500), default=None)

    # Nullable fields - Video intro
    intro_video_youtube: Mapped[str | None] = mapped_column(String(255), default=None)
    intro_video_wistia_identifier: Mapped[str | None] = mapped_column(String(255), default=None)

    # Nullable fields - Metadata
    keywords: Mapped[str | None] = mapped_column(String(500), default=None)
    duration: Mapped[str | None] = mapped_column(String(100), default=None)
    contact_information: Mapped[str | None] = mapped_column(Text, default=None)

    # JSON arrays stored as text
    chapter_ids: Mapped[str | None] = mapped_column(Text, default=None)  # JSON: [1, 2, 3]
    administrator_user_ids: Mapped[str | None] = mapped_column(Text, default=None)  # JSON: [10, 20]

    # Sync timestamps
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
