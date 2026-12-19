from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models.database as db
from app import config
from app.api import items, test, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init_db()
    yield


app = FastAPI(title=config.PROJECT_NAME, lifespan=lifespan)

app.include_router(users.router, prefix="/api/v1/users")
app.include_router(items.router, prefix="/api/v1/items")
app.include_router(test.router, prefix="/api/v1/test")
