from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

import app.models.users as usersdb
import app.schemas.users as USERSCHEMA
import app.utils.cryptography as cr
from app.models.tables import *


async def authenticate(session: AsyncSession, email: str, password: str):
    user = await usersdb.getUserFromEmail(session=session, email=email)
    if user == None:
        raise HTTPException(status_code=404, detail="User Does Not Exist")
    if user.auth_provider != "local" or user.password_hash is None:
        raise HTTPException(409, detail="User registered via Oauth")
    auth = cr.matchHash(hash=user.password_hash, password=password)
    if auth:
        return user
    return


async def registerUser(session: AsyncSession, values: USERSCHEMA.CreateUser):
    user = await usersdb.getUserFromEmail(session=session, email=values.email)
    if user != None:
        raise HTTPException(status_code=403, detail="This email is already registered")

    user = Users(
        **values.model_dump(exclude={"password"}),
        password_hash=cr.getHash(values.password),
    )
    await usersdb.insertUser(session=session, user=user)
    return user
