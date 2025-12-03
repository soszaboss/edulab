import uuid as uuid_pkg
from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from uuid6 import uuid7

from ...core.db.database import Base


class ThinkificProduct(Base):
    """Thinkific product (course or bundle) synchronized from Thinkific API"""

    __tablename__ = "thinkific_product"

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True, init=False)

    # Thinkific required fields
    thinkific_id: Mapped[int] = mapped_column(unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    productable_id: Mapped[int] = mapped_column(index=True)  # Course or Bundle ID
    productable_type: Mapped[str] = mapped_column(String(50), index=True)  # "Course" or "Bundle"

    # UUID for external references
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(UUID(as_uuid=True), default_factory=uuid7, unique=True)

    # Optional fields with defaults
    price: Mapped[float] = mapped_column(default=0.0)
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)  # published, draft
    private: Mapped[bool] = mapped_column(default=False)
    hidden: Mapped[bool] = mapped_column(default=False)
    subscription: Mapped[bool] = mapped_column(default=False)
    has_certificate: Mapped[bool] = mapped_column(default=False)

    # Nullable fields
    position: Mapped[int | None] = mapped_column(default=None)
    days_until_expiry: Mapped[int | None] = mapped_column(default=None)

    # SEO fields
    keywords: Mapped[str | None] = mapped_column(String(500), default=None)
    seo_title: Mapped[str | None] = mapped_column(String(255), default=None)
    seo_description: Mapped[str | None] = mapped_column(Text, default=None)

    # JSON arrays stored as text
    collection_ids: Mapped[str | None] = mapped_column(Text, default=None)  # JSON: [1, 2, 3]
    related_product_ids: Mapped[str | None] = mapped_column(Text, default=None)  # JSON: [10, 20]

    # Sync timestamps
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    thinkific_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)
