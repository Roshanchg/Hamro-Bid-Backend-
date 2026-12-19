from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import RefreshTokens


async def getRefreshTokenOfId(session: AsyncSession, id: UUID):
    rt = await session.get(ResourceWarning, id)
    return rt


async def getRefreshTokenOfToken(session: AsyncSession, tokenStr: str):
    rt = (
        await session.exec(select(RefreshTokens).where(RefreshTokens.token == tokenStr))
    ).first()
    return rt


async def addRefreshToken(session: AsyncSession, token: RefreshTokens):
    oldtoken = await getRefreshTokenOfToken(session=session, tokenStr=token.token)
    if oldtoken:
        await session.delete(oldtoken)
        await session.commit()
    session.add(token)
    await session.commit()


async def removeRefreshToken(session: AsyncSession, tokenstr: str):
    token = await getRefreshTokenOfToken(session=session, tokenStr=tokenstr)
    await session.delete(token)
    await session.commit()
