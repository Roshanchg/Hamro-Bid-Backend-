from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import config
from app.api import bid, items, users, watchlists
from app.api.ws import router as ws_router
from app.models.database import init_db
from app.services.ConnManager import manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await manager.start()
    yield
    await manager.stop()


mainapp = FastAPI(title=config.PROJECT_NAME, lifespan=lifespan)

mainapp.include_router(users.router, prefix="/api/v1/users")
mainapp.include_router(items.router, prefix="/api/v1/items")
mainapp.include_router(bid.router, prefix="/api/v1")
mainapp.include_router(watchlists.router, prefix="/api/v1/watchlists")
mainapp.include_router(ws_router, prefix="/api/v1")
