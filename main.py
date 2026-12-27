from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import config
from app.api import bid, items, users, watchlists
from app.api.ws import router as ws_router

mainapp = FastAPI(title=config.PROJECT_NAME)

mainapp.include_router(users.router, prefix="/api/v1/users")
mainapp.include_router(items.router, prefix="/api/v1/items")
mainapp.include_router(bid.router, prefix="/api/v1")
mainapp.include_router(watchlists.router, prefix="/api/v1/watchlists")
mainapp.include_router(ws_router, prefix="/api/v1")
