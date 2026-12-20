from uuid import UUID

from fastapi.exceptions import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import Items, WatchLists


async def getMyWatchlists(session: AsyncSession, user_id: UUID):
    watchlists = (
        await session.exec(select(WatchLists).where(WatchLists.user_id == user_id))
    ).all()
    return watchlists


async def addNewWatchlistWithCheck(session: AsyncSession, watchlist: WatchLists):
    item = await session.get(Items, watchlist.item_id)
    if item == None:
        raise HTTPException(404, "Item doesnot exist")
    if item.seller_id != None and item.seller_id == watchlist.user_id:
        raise HTTPException(406, "You are not allowed to Watchlist your own item")
    session.add(watchlist)
    await session.commit()


async def removeWatchlistWithCheck(session: AsyncSession, user_id: UUID, item_id: UUID):
    watchlist = (
        await session.exec(
            select(WatchLists).where(
                WatchLists.user_id == user_id and WatchLists.item_id == item_id
            )
        )
    ).first()
    if watchlist:
        await session.delete(watchlist)
        await session.commit()
    else:
        raise HTTPException(401, "Not Authorized")
