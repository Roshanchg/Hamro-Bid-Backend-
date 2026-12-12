from typing import Annotated 
from fastapi import Depends 
import app.models.database as db
from sqlmodel import Session

SessionDep=Annotated[Session, Depends(db.get_session)]