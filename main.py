from fastapi import FastAPI

from app import config
from app.api import items, test, users

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     await db.init_db()
#     yield


app = FastAPI(title=config.PROJECT_NAME)

app.include_router(users.router, prefix="/api/v1/users")
app.include_router(items.router, prefix="/api/v1/items")
app.include_router(test.router, prefix="/api/v1/test")
