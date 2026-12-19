from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app import config
from app.models.tables import *

_engine = None
_session_factory = None


def get_engine():
    global _engine
    if _engine == None:
        if config.DB_ENGINE_NAME == "sqlite":
            sqlite_file_name = config.DB_FILE_NAME
            sqlite_url = f"sqlite+aiosqlite:///{sqlite_file_name}.db"
            _engine = create_async_engine(sqlite_url)
        elif config.DB_ENGINE_NAME == "postgres":
            if config.DB_URL:
                _engine = create_async_engine(config.DB_URL)
            else:
                raise RuntimeError("DB_URL missing")
        else:
            raise RuntimeError("Unknown Engine Name")
    return _engine


def get_session_factory():
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            get_engine(), class_=AsyncSession, expire_on_commit=False
        )
    return _session_factory


async def init_db():
    async with get_engine().begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session():
    async with get_session_factory()() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]
