from fastapi import Depends
import app.config as config
from sqlmodel import create_engine, SQLModel, Session, select, func, asc, desc
from app.models.tables import *
from typing import Annotated
from fastapi import HTTPException, status

_engine=None
def get_engine():
    global _engine
    if _engine==None:
        if(config.DB_ENGINE_NAME=="sqlite"):
            sqlite_file_name=config.DB_FILE_NAME
            sqlite_url=f"sqlite:///{sqlite_file_name}.db"
            connect_args={"check_same_thread":False}
            engine=create_engine(sqlite_url,connect_args=connect_args)
            _engine=engine
    return _engine

def init_db():
    engine=get_engine()
    if(engine==None):
        raise( BaseException("No Engine Found"))
    else:
        SQLModel.metadata.create_all(engine)

def get_session():
    engine=get_engine()
    with Session(engine) as session:
        yield session
SessionDep=Annotated[Session, Depends(get_session)]
