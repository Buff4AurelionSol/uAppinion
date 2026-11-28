"""Cabecera de una tier list.

La lista pertenece a un usuario y declara el tipo de medio sobre el que
trabaja. Los niveles (tiers) y las entradas viven en tablas propias para
poder personalizar nombre, color y orden sin duplicar datos.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.config.db import Base

if TYPE_CHECKING:
    from backend.models.tierlist_entries import TierListEntry
    from backend.models.tierlist_tier import TierListTier
    from backend.models.user import User


class TierList(Base):
    __tablename__ = "tier_lists"
    __table_args__ = (
        CheckConstraint(
            "media_type IN ('books', 'movies', 'animes', 'series')",
            name="ck_tier_lists_media_type",
        ),
        Index("ix_tier_lists_user_media", "user_id", "media_type"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    media_type: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )

    user: Mapped["User"] = relationship("User", lazy="select")
    tiers: Mapped[list["TierListTier"]] = relationship(
        "TierListTier",
        back_populates="tier_list",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="TierListTier.rank",
    )
    entries: Mapped[list["TierListEntry"]] = relationship(
        "TierListEntry",
        back_populates="tier_list",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
