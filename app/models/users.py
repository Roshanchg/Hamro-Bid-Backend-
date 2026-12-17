import io
import os
import shutil

from fastapi import HTTPException
from sqlmodel import Session, select

from app.config import PROFILE_PIC_DIR
from app.models.tables import *


def getUsers(session: Session, offset: int = 0, limit: int = 10):
    users = session.exec(select(Users).offset(offset).limit(limit)).all()
    return users


def getUserFromId(session: Session, userId: UUID):
    user = session.get(Users, userId)
    return user


def getUserFromEmail(session: Session, email: str):
    user = session.exec(select(Users).where(Users.email == email)).first()
    return user


def insertUser(session: Session, user: Users):
    session.add(user)
    session.commit()


def removeUser(session: Session, userId: UUID):
    user = getUserFromId(session=session, userId=userId)
    if user == None:
        return
    session.delete(user)
    session.commit()


def setPfp(session: Session, path: str, user: Users):
    oldpfp = PROFILE_PIC_DIR.joinpath(user.profile_img_path)
    if os.path.isfile(oldpfp):
        os.remove(oldpfp)
    user.profile_img_path = path
    session.commit()
    session.refresh(user)
