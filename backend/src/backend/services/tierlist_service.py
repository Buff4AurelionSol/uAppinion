"""Servicio de tier lists.

Toda consulta lleva el ``user_id`` del usuario autenticado. La logica es
independiente del medio: las particularidades de libros, peliculas, etc.,
se resuelven en ``media_resolvers``.
"""

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.const.consts import DEFAULT_TIER_LABEL
from backend.models.tierlist import TierList
from backend.models.tierlist_entries import TierListEntry
from backend.models.tierlist_tier import TierListTier
from backend.schemas.tierlist import (
    EntryResponse,
    ItemsBatchUpdate,
    TierCreate,
    TierListCreate,
    TierListDetailResponse,
    TierListResponse,
    TierListUpdate,
    TierResponse,
    TierUpdate,
)
from backend.services.media_resolvers import (
    get_item_metadata,
    validate_item_reference,
)


async def _get_owned_list(
    user_id: str,
    tier_list_id: str,
    db: AsyncSession,
    with_children: bool = False,
) -> TierList:
    """Devuelve una lista del usuario o lanza 404 para no filtrar ajenas."""

    stmt = select(TierList).where(
        TierList.id == tier_list_id,
        TierList.user_id == user_id,
    )
    if with_children:
        stmt = stmt.options(
            selectinload(TierList.tiers),
            selectinload(TierList.entries),
        )
    tier_list = await db.scalar(stmt)
    if not tier_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontro la tier list",
        )
    return tier_list


async def _get_tier(
    tier_list_id: str,
    tier_id: str,
    db: AsyncSession,
) -> TierListTier:
    tier = await db.scalar(
        select(TierListTier).where(
            TierListTier.id == tier_id,
            TierListTier.tier_list_id == tier_list_id,
        )
    )
    if not tier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontro el tier en esta tier list",
        )
    return tier


async def _ordered_tier_ids(tier_list_id: str, db: AsyncSession) -> list[str]:
    """Devuelve los ids de los tiers de una lista ordenados por posicion."""

    tiers = (
        await db.scalars(
            select(TierListTier)
            .where(TierListTier.tier_list_id == tier_list_id)
            .order_by(TierListTier.rank, TierListTier.id)
        )
    ).all()
    return [tier.id for tier in tiers]


async def _apply_tier_order(
    tier_list_id: str,
    ordered_ids: list[str],
    db: AsyncSession,
) -> None:
    """Reordena los tiers en dos fases para no chocar con el UNIQUE de rank.

    Primero se asignan ranks temporales negativos y despues los definitivos.
    Así se pueden intercambiar dos tiers sin violar la restriccion en ningun
    momento de la transaccion.
    """

    tiers = {
        tier.id: tier
        for tier in (
            await db.scalars(
                select(TierListTier).where(
                    TierListTier.tier_list_id == tier_list_id
                )
            )
        ).all()
    }
    if len(ordered_ids) != len(tiers) or set(ordered_ids) != set(tiers):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El orden debe incluir todos los tiers de la lista una sola vez",
        )

    for offset, tier_id in enumerate(ordered_ids, start=1):
        tiers[tier_id].rank = -offset
    await db.flush()

    for rank, tier_id in enumerate(ordered_ids):
        tiers[tier_id].rank = rank
    await db.flush()


async def _build_detail(
    tier_list: TierList,
    db: AsyncSession,
) -> TierListDetailResponse:
    """Compone la respuesta plana con la metadata ya resuelta."""

    metadata = await get_item_metadata(
        tier_list.media_type,
        [entry.item_ref for entry in tier_list.entries],
        db,
    )
    tier_order = {tier.id: tier.rank for tier in tier_list.tiers}
    entries = sorted(
        tier_list.entries,
        key=lambda entry: (tier_order.get(entry.tier_id, 0), entry.position),
    )
    base = TierListResponse.model_validate(tier_list).model_dump()
    return TierListDetailResponse(
        **base,
        tiers=[TierResponse.model_validate(tier) for tier in tier_list.tiers],
        items=[
            EntryResponse.model_validate(entry).model_copy(
                update={"item_metadata": metadata.get(entry.item_ref)}
            )
            for entry in entries
        ],
    )


async def create_tier_list(
    user_id: str,
    payload: TierListCreate,
    db: AsyncSession,
) -> TierList:
    """Crea la lista y su tier por defecto (mas los tiers que envie el cliente)."""

    if any(tier.id == payload.default_tier_id for tier in payload.tiers):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El id del tier por defecto no puede repetirse",
        )

    # El tier por defecto va al final para no chocar con ranks personalizados.
    default_rank = max((tier.rank for tier in payload.tiers), default=-1) + 1

    tier_list = TierList(
        id=payload.id,
        user_id=user_id,
        media_type=payload.media_type,
        title=payload.title,
        description=payload.description,
        is_public=payload.is_public,
    )
    tier_list.tiers.append(
        TierListTier(
            id=payload.default_tier_id,
            tier_list_id=payload.id,
            label=DEFAULT_TIER_LABEL,
            color=None,
            rank=default_rank,
            is_default=True,
        )
    )
    for tier in payload.tiers:
        tier_list.tiers.append(
            TierListTier(
                id=tier.id,
                tier_list_id=payload.id,
                label=tier.label,
                color=tier.color,
                rank=tier.rank,
            )
        )

    db.add(tier_list)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una tier list con ese id o hay tiers duplicados",
        )
    await db.refresh(tier_list)
    return tier_list


async def get_my_tier_lists(
    user_id: str,
    db: AsyncSession,
    media_type: str | None = None,
) -> list[TierList]:
    stmt = select(TierList).where(TierList.user_id == user_id)
    if media_type:
        stmt = stmt.where(TierList.media_type == media_type)
    stmt = stmt.order_by(TierList.created_at.desc())
    return list((await db.scalars(stmt)).all())


async def get_tier_list_detail(
    user_id: str,
    tier_list_id: str,
    db: AsyncSession,
) -> TierListDetailResponse:
    tier_list = await _get_owned_list(
        user_id, tier_list_id, db, with_children=True
    )
    return await _build_detail(tier_list, db)


async def update_tier_list(
    user_id: str,
    tier_list_id: str,
    payload: TierListUpdate,
    db: AsyncSession,
) -> TierList:
    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(tier_list, key, value)
    await db.commit()
    await db.refresh(tier_list)
    return tier_list


async def delete_tier_list(
    user_id: str,
    tier_list_id: str,
    db: AsyncSession,
) -> dict[str, str]:
    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    await db.delete(tier_list)
    await db.commit()
    return {"message": "Tier list eliminada"}


async def create_tier(
    user_id: str,
    tier_list_id: str,
    payload: TierCreate,
    db: AsyncSession,
) -> TierListTier:
    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    tier = TierListTier(
        id=payload.id,
        tier_list_id=tier_list.id,
        label=payload.label,
        color=payload.color,
        rank=-1,
    )
    db.add(tier)
    try:
        await db.flush()
        ordered_ids = await _ordered_tier_ids(tier_list.id, db)
        ordered_ids.remove(tier.id)
        target = min(payload.rank, len(ordered_ids))
        ordered_ids.insert(target, tier.id)
        await _apply_tier_order(tier_list.id, ordered_ids, db)
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un tier con ese id o nombre en la lista",
        )
    await db.refresh(tier)
    return tier


async def update_tier(
    user_id: str,
    tier_list_id: str,
    tier_id: str,
    payload: TierUpdate,
    db: AsyncSession,
) -> TierListTier:
    """Cambia nombre, color y/o posicion de un tier personalizable."""

    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    tier = await _get_tier(tier_list.id, tier_id, db)
    changes = payload.model_dump(exclude_unset=True)
    new_rank = changes.pop("rank", None)
    for key, value in changes.items():
        setattr(tier, key, value)
    try:
        if new_rank is not None:
            ordered_ids = await _ordered_tier_ids(tier_list.id, db)
            ordered_ids.remove(tier.id)
            ordered_ids.insert(min(new_rank, len(ordered_ids)), tier.id)
            await _apply_tier_order(tier_list.id, ordered_ids, db)
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe otro tier con ese nombre en la lista",
        )
    await db.refresh(tier)
    return tier


async def reorder_tiers(
    user_id: str,
    tier_list_id: str,
    tier_ids: list[str],
    db: AsyncSession,
) -> TierListDetailResponse:
    """Establece el orden completo de los tiers de una lista."""

    tier_list = await _get_owned_list(
        user_id, tier_list_id, db, with_children=True
    )
    list_id = tier_list.id
    if len(tier_ids) != len(set(tier_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El orden contiene tiers repetidos",
        )
    await _apply_tier_order(list_id, tier_ids, db)
    await db.commit()
    return await get_tier_list_detail(user_id, list_id, db)


async def delete_tier(
    user_id: str,
    tier_list_id: str,
    tier_id: str,
    db: AsyncSession,
) -> dict[str, str]:
    """Borra un tier y recoloca sus entradas en el tier por defecto."""

    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    tier = await _get_tier(tier_list.id, tier_id, db)

    if tier.is_default:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar el tier por defecto",
        )

    default_tier = await db.scalar(
        select(TierListTier).where(
            TierListTier.tier_list_id == tier_list.id,
            TierListTier.is_default.is_(True),
        )
    )
    if not default_tier:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La lista no tiene un tier por defecto",
        )

    await db.execute(
        update(TierListEntry)
        .where(
            TierListEntry.tier_list_id == tier_list.id,
            TierListEntry.tier_id == tier.id,
        )
        .values(tier_id=default_tier.id)
    )
    await db.flush()
    await db.delete(tier)
    await db.commit()
    return {"message": "Tier eliminado; sus entradas pasaron al tier por defecto"}


async def update_items(
    user_id: str,
    tier_list_id: str,
    payload: ItemsBatchUpdate,
    db: AsyncSession,
) -> TierListDetailResponse:
    """Reemplaza el array completo de entradas en una sola transaccion."""

    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    list_id = tier_list.id

    tiers = {
        tier.id: tier
        for tier in (
            await db.scalars(
                select(TierListTier).where(
                    TierListTier.tier_list_id == tier_list.id
                )
            )
        ).all()
    }
    existing = {
        entry.id: entry
        for entry in (
            await db.scalars(
                select(TierListEntry).where(
                    TierListEntry.tier_list_id == tier_list.id
                )
            )
        ).all()
    }

    incoming_ids: set[str] = set()
    for item in payload.items:
        if item.id in incoming_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Entrada repetida: {item.id}",
            )
        incoming_ids.add(item.id)

        if item.tier_id not in tiers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El tier no pertenece a esta tier list",
            )

        await validate_item_reference(
            tier_list.media_type, item.item_ref, item.book, db
        )

        entry = existing.get(item.id)
        if entry:
            entry.item_ref = item.item_ref
            entry.tier_id = item.tier_id
            entry.position = item.position
        else:
            db.add(
                TierListEntry(
                    id=item.id,
                    tier_list_id=tier_list.id,
                    tier_id=item.tier_id,
                    item_ref=item.item_ref,
                    position=item.position,
                )
            )

    for entry_id, entry in existing.items():
        if entry_id not in incoming_ids:
            await db.delete(entry)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Una obra esta repetida en esta tier list",
        )

    return await get_tier_list_detail(user_id, list_id, db)


async def delete_item(
    user_id: str,
    tier_list_id: str,
    entry_id: str,
    db: AsyncSession,
) -> dict[str, str]:
    tier_list = await _get_owned_list(user_id, tier_list_id, db)
    entry = await db.scalar(
        select(TierListEntry).where(
            TierListEntry.id == entry_id,
            TierListEntry.tier_list_id == tier_list.id,
        )
    )
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontro la entrada",
        )
    await db.delete(entry)
    await db.commit()
    return {"message": "Entrada eliminada"}
