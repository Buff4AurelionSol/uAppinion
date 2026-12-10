"""Esquemas de entrada y salida del modulo de tier lists.

Los identificadores los genera el cliente, igual que ocurre con
``user_books.id`` y ``reviews.id`` en el resto del proyecto.
"""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.book import BookCreate

MediaType = Literal["books", "movies", "animes", "series"]


class TierBase(BaseModel):
    id: str = Field(min_length=1, max_length=36)
    label: str = Field(min_length=1, max_length=20)
    color: str | None = Field(default=None, max_length=20)
    rank: int = Field(ge=0)


class TierCreate(TierBase):
    """Nivel nuevo. El frontend envia siempre su propio UUID."""


class TierUpdate(BaseModel):
    """Cambios parciales: nombre, color y/o posicion del tier."""

    label: str | None = Field(default=None, min_length=1, max_length=20)
    color: str | None = Field(default=None, max_length=20)
    rank: int | None = Field(default=None, ge=0)


class TiersReorder(BaseModel):
    """Orden completo de los tiers; el indice del array es el rank final."""

    tier_ids: list[str] = Field(default_factory=list)


class TierResponse(TierBase):
    is_default: bool = False
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TierListCreate(BaseModel):
    id: str = Field(min_length=1, max_length=36)
    title: str = Field(min_length=1, max_length=150)
    media_type: MediaType
    description: str | None = None
    is_public: bool = False
    # Campo legado: el frontend aun lo envia; el backend no crea tier por defecto.
    default_tier_id: str | None = Field(default=None, max_length=36)
    tiers: list[TierCreate] = Field(default_factory=list)


class TierListUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    is_public: bool | None = None


class TierListResponse(BaseModel):
    id: str
    user_id: str
    title: str
    media_type: str
    description: str | None = None
    is_public: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class EntryBase(BaseModel):
    id: str = Field(min_length=1, max_length=36)
    item_ref: str = Field(min_length=1, max_length=255)
    tier_id: str = Field(min_length=1, max_length=36)
    position: int = Field(ge=0)


class EntryCreate(EntryBase):
    """``book`` solo se usa para dar de alta un libro que aun no existe."""

    book: BookCreate | None = None


class EntryResponse(EntryBase):
    created_at: datetime | None = None
    # Se llama item_metadata para no chocar con DeclarativeBase.metadata.
    # En JSON se expone como "metadata" gracias al alias.
    item_metadata: dict[str, Any] | None = Field(
        default=None,
        validation_alias="item_metadata",
        serialization_alias="metadata",
    )

    model_config = ConfigDict(from_attributes=True)


class ItemsBatchUpdate(BaseModel):
    items: list[EntryCreate] = Field(default_factory=list)


class TierListDetailResponse(TierListResponse):
    tiers: list[TierResponse] = Field(default_factory=list)
    items: list[EntryResponse] = Field(default_factory=list)
