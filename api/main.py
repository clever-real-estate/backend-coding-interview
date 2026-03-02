from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import close_pool, init_pool
from db_init import init_db
from routes.photos import router as photos_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_pool()
    await init_db()
    yield
    await close_pool()


app = FastAPI(
    title="Photos API",
    description=(
        "RESTful API for querying Pexels photo data. "
        "All endpoints require an `x-api-key` header."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(photos_router)
