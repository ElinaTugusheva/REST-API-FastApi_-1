from fastapi import FastAPI, Depends, Query, HTTPException, status
from typing import Annotated, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from lifespan import lifespan
from database import AsyncSessionLocal
from dependencies import get_db_session

import models, schemas
from services import (
    create_advertisement,
    get_advertisement,
    update_advertisement,
    delete_advertisement,
    search_advertisements
)

# Создаём тип для зависимости сессии
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]

app = FastAPI(
    title="Advertisement Service",
    description="Сервис объявлений",
    version="1.0.0",
    lifespan=lifespan
)

# ---------- Корневой эндпоинт ----------
@app.get("/")
async def root():
    """
    Проверка работоспособности сервиса
    """
    return {
        "message": "Добро пожаловать в сервис объявлений!",
        "docs": "/docs",
        "endpoints": {
            "create": "POST /advertisement",
            "get_by_id": "GET /advertisement/{id}",
            "update": "PATCH /advertisement/{id}",
            "delete": "DELETE /advertisement/{id}",
            "search": "GET /advertisement?title=&author=&price_min=&price_max="
        }
    }


# ---------- Создание объявления ----------
@app.post(
    "/advertisement",
    response_model=schemas.CreateAdvertisementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать объявление",
    description="Создаёт новое объявление с указанными параметрами"
)
async def create_advertisement_endpoint(
        session: SessionDep,
        request_data: schemas.CreateAdvertisementRequest
):
    new_ad = await create_advertisement(
        session=session,
        orm_model=models.Advertisement,
        item_data=request_data
    )
    return schemas.CreateAdvertisementResponse(id=new_ad.id)


# ---------- Получение объявления по ID ----------
@app.get(
    "/advertisement/{advertisement_id}",
    response_model=schemas.GetAdvertisementResponse,
    summary="Получить объявление по ID",
    description="Возвращает полную информацию об объявлении"
)
async def get_advertisement_endpoint(
        session: SessionDep,
        advertisement_id: int
):
    ad = await get_advertisement(
        session=session,
        orm_model=models.Advertisement,
        item_id=advertisement_id
    )
    # Преобразуем created_at в строку ISO формата
    response_data = ad.to_dict()
    return schemas.GetAdvertisementResponse(**response_data)


# ---------- Обновление объявления ----------
@app.patch(
    "/advertisement/{advertisement_id}",
    response_model=schemas.UpdateAdvertisementResponse,
    summary="Обновить объявление",
    description="Обновляет указанные поля существующего объявления"
)
async def update_advertisement_endpoint(
        session: SessionDep,
        advertisement_id: int,
        request_data: schemas.UpdateAdvertisementRequest
):
    updated_ad = await update_advertisement(
        session=session,
        orm_model=models.Advertisement,
        item_id=advertisement_id,
        update_data=request_data
    )
    response_data = updated_ad.to_dict()
    return schemas.UpdateAdvertisementResponse(**response_data)


# ---------- Удаление объявления ----------
@app.delete(
    "/advertisement/{advertisement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить объявление",
    description="Удаляет объявление из базы данных"
)
async def delete_advertisement_endpoint(
        session: SessionDep,
        advertisement_id: int
):
    await delete_advertisement(
        session=session,
        orm_model=models.Advertisement,
        item_id=advertisement_id
    )
    return None


# ---------- Поиск объявлений ----------
@app.get(
    "/advertisement",
    response_model=list[schemas.SearchAdvertisementsResponse],
    summary="Поиск объявлений",
    description="Ищет объявления по указанным критериям. Поддерживается частичное совпадение."
)
async def search_advertisements_endpoint(
        session: SessionDep,
        title: Optional[str] = Query(None, description="Поиск по заголовку", min_length=1),
        description: Optional[str] = Query(None, description="Поиск по описанию", min_length=1),
        author: Optional[str] = Query(None, description="Поиск по автору", min_length=1),
        price_min: Optional[float] = Query(None, description="Минимальная цена", ge=0),
        price_max: Optional[float] = Query(None, description="Максимальная цена", ge=0),
        created_at_from: Optional[datetime] = Query(None, description="Начальная дата создания (ISO формат)"),
        created_at_to: Optional[datetime] = Query(None, description="Конечная дата создания (ISO формат)")
):

    # Проверяем корректность диапазона цен
    if price_min is not None and price_max is not None and price_min > price_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="price_min cannot be greater than price_max"
        )

    if created_at_from is not None and created_at_to is not None and created_at_from > created_at_to:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="created_at_from cannot be greater than created_at_to"
        )

    results = await search_advertisements(
        session=session,
        orm_model=models.Advertisement,
        title=title,
        description=description,
        author=author,
        price_min=price_min,
        price_max=price_max,
        created_at_from=created_at_from,
        created_at_to=created_at_to
    )

    # Преобразуем каждый результат в словарь и затем в Pydantic модель
    return [schemas.SearchAdvertisementsResponse(**ad.to_dict()) for ad in results]