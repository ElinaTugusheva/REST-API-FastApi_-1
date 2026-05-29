from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from typing import Optional, List

import models, schemas
from sqlalchemy import select, or_


# ---------- Функции для работы с объявлениями ----------

async def create_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_data: schemas.CreateAdvertisementRequest
) -> models.Advertisement:
    """
    Создание нового объявления.
    """
    new_item = orm_model(**item_data.model_dump())
    session.add(new_item)
    await session.commit()
    await session.refresh(new_item)
    return new_item


async def get_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_id: int
) -> models.Advertisement:
    """
    Получает объявление по ID или выбрасывает 404.
    """
    stmt = select(orm_model).where(orm_model.id == item_id)
    result = await session.execute(stmt)
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Advertisement with id {item_id} not found"
        )
    return item


async def update_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_id: int,
        update_data: schemas.UpdateAdvertisementRequest
) -> models.Advertisement:
    """
    Обновляет объявление.
    """
    item = await get_advertisement(session, orm_model, item_id)

    # Преобразуем update_data в словарь, исключая поля со значением None
    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(item, key, value)

    await session.commit()
    await session.refresh(item)
    return item


async def delete_advertisement(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        item_id: int
) -> None:
    """
    Удаляет объявление.
    """
    item = await get_advertisement(session, orm_model, item_id)
    await session.delete(item)
    await session.commit()


async def search_advertisements(
        session: AsyncSession,
        orm_model: type[models.Advertisement],
        title: Optional[str] = None,
        description: Optional[str] = None,
        author: Optional[str] = None,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        created_at_from: Optional[datetime] = None,
        created_at_to: Optional[datetime] = None
) -> List[models.Advertisement]:
    """
    Поиск объявлений по различным критериям.
    """
    stmt = select(orm_model)

    # Добавляем фильтры
    if title:
        stmt = stmt.where(orm_model.title.ilike(f"%{title}%"))

    if description:
        stmt = stmt.where(orm_model.description.ilike(f"%{description}%"))

    if author:
        stmt = stmt.where(orm_model.author.ilike(f"%{author}%"))

    if price_min is not None:
        stmt = stmt.where(orm_model.price >= price_min)

    if price_max is not None:
        stmt = stmt.where(orm_model.price <= price_max)

    if created_at_from is not None:
        stmt = stmt.where(orm_model.created_at >= created_at_from)

    if created_at_to is not None:
        stmt = stmt.where(orm_model.created_at <= created_at_to)

    # Сортируем по дате создания (новые сначала)
    stmt = stmt.order_by(orm_model.created_at.desc())

    result = await session.execute(stmt)
    items = result.scalars().all()
    return items