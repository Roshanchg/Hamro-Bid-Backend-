from fastapi import FastAPI

from app import config
from app.api import items, test, users

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     await db.init_db()
#     yield


mainapp = FastAPI(title=config.PROJECT_NAME)

mainapp.include_router(users.router, prefix="/api/v1/users")
mainapp.include_router(items.router, prefix="/api/v1/items")
mainapp.include_router(test.router, prefix="/api/v1")
