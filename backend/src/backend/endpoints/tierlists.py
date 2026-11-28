"""Rutas REST del modulo de tier lists.

Todas requieren sesion. El ``user_id`` nunca viene del cliente: se toma del
token con ``get_current_user``.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config.db import get_db
from backend.schemas.tierlist import (
    ItemsBatchUpdate,
    MediaType,
    TierCreate,
    TierListCreate,
    TierListDetailResponse,
    TierListResponse,
    TierListUpdate,
    TierResponse,
    TierUpdate,
    TiersReorder,
)
from backend.services import tierlist_service as service
from backend.services.auth import get_current_user

router = APIRouter()


@router.post(
    "/tierlists",
    response_model=TierListResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tier_list(
    payload: TierListCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.create_tier_list(current_user.id, payload, db)


@router.get("/tierlists", response_model=list[TierListResponse])
async def get_my_tier_lists(
    media_type: MediaType | None = Query(
        None, description="Filtrar por tipo de medio"
    ),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.get_my_tier_lists(current_user.id, db, media_type)


@router.get("/tierlists/{tier_list_id}", response_model=TierListDetailResponse)
async def get_tier_list(
    tier_list_id: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.get_tier_list_detail(current_user.id, tier_list_id, db)


@router.patch("/tierlists/{tier_list_id}", response_model=TierListResponse)
async def update_tier_list(
    tier_list_id: str,
    payload: TierListUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.update_tier_list(
        current_user.id, tier_list_id, payload, db
    )


@router.delete("/tierlists/{tier_list_id}")
async def delete_tier_list(
    tier_list_id: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.delete_tier_list(current_user.id, tier_list_id, db)


@router.post(
    "/tierlists/{tier_list_id}/tiers",
    response_model=TierResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_tier(
    tier_list_id: str,
    payload: TierCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.create_tier(current_user.id, tier_list_id, payload, db)


@router.patch("/tierlists/{tier_list_id}/tiers/{tier_id}", response_model=TierResponse)
async def update_tier(
    tier_list_id: str,
    tier_id: str,
    payload: TierUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Permite cambiar el nombre, el color y la posicion del tier."""

    return await service.update_tier(
        current_user.id, tier_list_id, tier_id, payload, db
    )


@router.put("/tierlists/{tier_list_id}/tiers/order", response_model=TierListDetailResponse)
async def reorder_tiers(
    tier_list_id: str,
    payload: TiersReorder,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Reordena todos los tiers de una lista de una sola vez."""

    return await service.reorder_tiers(
        current_user.id, tier_list_id, payload.tier_ids, db
    )


@router.delete("/tierlists/{tier_list_id}/tiers/{tier_id}")
async def delete_tier(
    tier_list_id: str,
    tier_id: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.delete_tier(current_user.id, tier_list_id, tier_id, db)


@router.put(
    "/tierlists/{tier_list_id}/items",
    response_model=TierListDetailResponse,
)
async def update_items(
    tier_list_id: str,
    payload: ItemsBatchUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Reemplaza el array completo de entradas (drag and drop)."""

    return await service.update_items(current_user.id, tier_list_id, payload, db)


@router.delete("/tierlists/{tier_list_id}/items/{entry_id}")
async def delete_item(
    tier_list_id: str,
    entry_id: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await service.delete_item(
        current_user.id, tier_list_id, entry_id, db
    )
