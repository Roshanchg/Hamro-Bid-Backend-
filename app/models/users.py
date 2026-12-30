import os

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import PROFILE_PIC_DIR
from app.models.tables import *


async def getUsers(session: AsyncSession, offset: int = 0, limit: int = 10):
    users = (await session.exec(select(Users).offset(offset).limit(limit))).all()
    return users


async def getUserFromId(session: AsyncSession, userId: UUID):
    user = await session.get(Users, userId)
    return user


async def getUserFromEmail(session: AsyncSession, email: str):
    user = (await session.exec(select(Users).where(Users.email == email))).first()
    return user


async def insertUser(session: AsyncSession, user: Users):
    session.add(user)
    await session.commit()


async def removeUser(session: AsyncSession, userId: UUID):
    user = await getUserFromId(session=session, userId=userId)
    if user == None:
        return
    await session.delete(user)
    await session.commit()


async def setPfp(session: AsyncSession, path: str, user: Users):
    oldpfp = PROFILE_PIC_DIR.joinpath(user.profile_img_path)
    if os.path.isfile(oldpfp):
        os.remove(oldpfp)
    user.profile_img_path = path
    await session.commit()
    await session.refresh(user)


async def updatePassword(session: AsyncSession, user: Users, new_pass: str):
    user.password_hash = new_pass
    await session.commit()
