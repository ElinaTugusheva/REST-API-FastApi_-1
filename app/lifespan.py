from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Код ДО yield выполнится при старте приложения
    print("Starting up Advertisement Service...")
    async with engine.begin() as conn:
        # Создаём все таблицы
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables created successfully")
    yield
    # Код ПОСЛЕ yield выполнится при остановке приложения
    print("Shutting down Advertisement Service...")
    await engine.dispose()
    print("Database connections closed")