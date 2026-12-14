from contextlib import asynccontextmanager

from fastapi import FastAPI
from app import config
from app.api import users,items
import app.models.database as db

@asynccontextmanager
async def lifespan(app:FastAPI):
    db.init_db()
    yield

app=FastAPI(
    title=config.PROJECT_NAME,
    lifespan=lifespan
)

app.include_router(users.router,prefix="/api/v1/users")
app.include_router(items.router,prefix="/api/v1/items")