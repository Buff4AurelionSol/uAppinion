"""Entrada de una tier list.

Guarda la referencia a la obra (item_ref) y el tier al que pertenece, pero
nunca los datos de la obra. El FK compuesto garantiza que el tier elegido
pertenezca a la misma lista que la entrada.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.config.db import Base

if TYPE_CHECKING:
    from backend.models.tierlist import TierList
    from backend.models.tierlist_tier import TierListTier


class TierListEntry(Base):
    __tablename__ = "tier_list_entries"
    __table_args__ = (
        UniqueConstraint("tier_list_id", "item_ref", name="uq_entry_item_per_list"),
        ForeignKeyConstraint(
            ["tier_id", "tier_list_id"],
            ["tier_list_tiers.id", "tier_list_tiers.tier_list_id"],
            name="fk_entry_tier_same_list",
            ondelete="CASCADE",
        ),
        Index("ix_entry_order", "tier_list_id", "tier_id", "position"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tier_list_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("tier_lists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tier_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    item_ref: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    tier_list: Mapped["TierList"] = relationship("TierList", back_populates="entries")
    tier: Mapped["TierListTier"] = relationship(
        "TierListTier",
        back_populates="entries",
        viewonly=True,
    )
