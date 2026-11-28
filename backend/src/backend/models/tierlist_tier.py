"""Nivel personalizable de una tier list.

Cada lista define sus propios niveles: etiqueta, color, posicion y si es
el nivel por defecto al que se recolocan las entradas cuando se borra un
tier. Al vivir en su propia tabla, renombrar un tier es una sola UPDATE.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.config.db import Base

if TYPE_CHECKING:
    from backend.models.tierlist import TierList
    from backend.models.tierlist_entries import TierListEntry


class TierListTier(Base):
    __tablename__ = "tier_list_tiers"
    __table_args__ = (
        # Necesario para poder referenciar (id, tier_list_id) desde entries.
        UniqueConstraint("id", "tier_list_id", name="uq_tier_id_list"),
        UniqueConstraint("tier_list_id", "label", name="uq_tier_label_list"),
        UniqueConstraint("tier_list_id", "rank", name="uq_tier_rank_list"),
        Index("ix_tier_list_tiers_order", "tier_list_id", "rank"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tier_list_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("tier_lists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    label: Mapped[str] = mapped_column(String(20), nullable=False)
    color: Mapped[str | None] = mapped_column(String(20), nullable=True)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    is_default: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    tier_list: Mapped["TierList"] = relationship("TierList", back_populates="tiers")
    entries: Mapped[list["TierListEntry"]] = relationship(
        "TierListEntry",
        back_populates="tier",
        viewonly=True,
    )
