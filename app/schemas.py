from pydantic import BaseModel, Field
from typing import Optional

# ---------- Схемы для создания объявления ----------
class CreateAdvertisementRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    author: str = Field(..., min_length=1, max_length=100)


class CreateAdvertisementResponse(BaseModel):
    id: int


# ---------- Схемы для получения объявления ----------
class GetAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    author: str
    created_at: Optional[str] = None


# ---------- Схемы для обновления объявления ----------
class UpdateAdvertisementRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    price: Optional[float] = Field(None, gt=0)
    author: Optional[str] = Field(None, min_length=1, max_length=100)


class UpdateAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    author: str
    created_at: Optional[str] = None


# ---------- Схемы для поиска объявлений ----------
class SearchAdvertisementsResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    author: str
    created_at: Optional[str] = None


# ---------- Общие схемы ----------
class OKResponse(BaseModel):
    status: str = "ok"


class MessageResponse(BaseModel):
    message: str