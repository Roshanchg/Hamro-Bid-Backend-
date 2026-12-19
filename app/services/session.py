from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import HTTPException, Request
from fastapi.websockets import WebSocket
from jose import JWTError, jwt
from sqlmodel.ext.asyncio.session import AsyncSession

import app.models.refresh_tokens as refdb
import app.models.users as usersdb
from app.config import JWT_ALGORITHM, JWT_SECRET
from app.models.database import SessionDep
from app.models.tables import *


def create_access_token(user_id: UUID):
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    return jwt.encode(
        {"sub": str(user_id), "exp": expire},
        key=JWT_SECRET,  # pyright: ignore
        algorithm=JWT_ALGORITHM,  # pyright: ignore
    )


def validate_token(token: str):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])  # type: ignore
        user_id = UUID(payload.get("sub"))
        return user_id
    except (JWTError, ValueError):
        return None


def create_refresh_token(user_id: UUID):
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    return jwt.encode(
        {"sub": str(user_id), "exp": expire},
        key=JWT_SECRET,  # type: ignore
        algorithm=JWT_ALGORITHM,  # type: ignore
    )


async def create_new_session(session: AsyncSession, userId: UUID):
    accessTokenStr = create_access_token(user_id=userId)
    refreshTokenStr = create_refresh_token(user_id=userId)
    refTokenObj = RefreshTokens(
        token=refreshTokenStr,
        user_id=userId,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )
    await refdb.addRefreshToken(session=session, token=refTokenObj)
    return (accessTokenStr, refreshTokenStr)


async def refresh_access_token(session: AsyncSession, refresh_token: str):
    user_id = validate_token(refresh_token)
    if not user_id:
        return
    refTokenObj = await refdb.getRefreshTokenOfToken(
        session=session, tokenStr=refresh_token
    )
    if not refTokenObj:
        return
    if refTokenObj.expires_at <= datetime.now(timezone.utc):
        await refdb.removeRefreshToken(session=session, tokenstr=refTokenObj.token)
    newAccessToken = create_access_token(user_id=user_id)
    return newAccessToken


async def removeSessionFromRef(session: AsyncSession, refresh_token: str):
    await refdb.removeRefreshToken(session=session, tokenstr=refresh_token)


async def get_current_user(request: Request, session: SessionDep):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(401, "Access Token Expired")

    try:
        user_id = validate_token(token=token)
        if not user_id:
            raise HTTPException(401, "User not found")
        user = await usersdb.getUserFromId(session=session, userId=user_id)
        if not user:
            raise HTTPException(401, "User not found")
        return user
    except (JWTError, ValueError):
        raise HTTPException(401, "Invalid Token")


async def get_user_from_ref_token(request: Request, session: SessionDep):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(401, "Not Authenticated")
    try:
        user_id = validate_token(token=token)
        if not user_id:
            raise HTTPException(401, "User not found")
        user = await usersdb.getUserFromId(session=session, userId=user_id)
        if not user:
            raise HTTPException(401, "User not found")
        return user
    except (JWTError, ValueError):
        raise HTTPException(401, "Invalid Token")


async def get_current_user_ws(ws: WebSocket, session: SessionDep):
    token = ws.cookies.get("access_token")
    if not token:
        raise HTTPException(400, "Access Token Expired")

    try:
        user_id = validate_token(token=token)
        if not user_id:
            raise HTTPException(401, "User not found")
        user = await usersdb.getUserFromId(session=session, userId=user_id)
        if not user:
            raise HTTPException(401, "User not found")
        return user
    except (JWTError, ValueError):
        raise HTTPException(401, "Invalid Token")
