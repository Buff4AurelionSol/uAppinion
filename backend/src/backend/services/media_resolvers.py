"""Registro de resolvedores por tipo de medio.

Anadir un medio nuevo (peliculas, animes, series) no requiere tocar el
servicio de tier lists: basta con escribir un validador y un resolvedor de
metadata y registrarlos en los diccionarios de abajo.
"""

from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.models.book import Book
from backend.schemas.book import BookCreate, BookResponse
from backend.services.book import get_or_create_book

MetadataResolver = Callable[
    [AsyncSession, list[str]], Awaitable[dict[str, dict[str, Any]]]
]
ItemValidator = Callable[
    [AsyncSession, str, Any], Awaitable[None]
]


async def resolve_books_metadata(
    db: AsyncSession,
    item_refs: list[str],
) -> dict[str, dict[str, Any]]:
    """Devuelve los libros de una lista indexados por ``books.key``."""

    if not item_refs:
        return {}

    stmt = (
        select(Book)
        .where(Book.key.in_(item_refs))
        .options(selectinload(Book.authors), selectinload(Book.genres))
    )
    books = (await db.scalars(stmt)).all()
    return {
        book.key: BookResponse.model_validate(book).model_dump()
        for book in books
    }


async def validate_book_item(
    db: AsyncSession,
    item_ref: str,
    payload: BookCreate | None,
) -> None:
    """Comprueba que el libro exista o lo crea con el payload de OpenLibrary."""

    if payload is not None:
        if payload.key != item_ref:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La clave del libro no coincide con item_ref",
            )
        await get_or_create_book(payload, db)
        return

    book = await db.scalar(select(Book).where(Book.key == item_ref))
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El libro no existe en el catalogo",
        )


METADATA_RESOLVERS: dict[str, MetadataResolver] = {
    "books": resolve_books_metadata,
}

ITEM_VALIDATORS: dict[str, ItemValidator] = {
    "books": validate_book_item,
}


async def get_item_metadata(
    media_type: str,
    item_refs: list[str],
    db: AsyncSession,
) -> dict[str, dict[str, Any]]:
    """Resuelve metadata en bloque. Si el medio no tiene resolvedor, no hay datos."""

    resolver = METADATA_RESOLVERS.get(media_type)
    if not resolver:
        return {}
    return await resolver(db, item_refs)


async def validate_item_reference(
    media_type: str,
    item_ref: str,
    payload: Any,
    db: AsyncSession,
) -> None:
    """Valida una referencia antes de escribirla en una entrada."""

    validator = ITEM_VALIDATORS.get(media_type)
    if not validator:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El medio '{media_type}' aun no tiene validador configurado",
        )
    await validator(db, item_ref, payload)
