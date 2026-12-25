from uuid import UUID

from fastapi.exceptions import HTTPException
from sqlalchemy.sql.functions import coalesce
from sqlmodel import desc, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import ItemImages, Items, Users, WatchLists


async def getMyWatchlists(session: AsyncSession, user_id: UUID):

    stmt = (
        select(
            WatchLists,
            Items,
            func.coalesce(func.array_agg(ItemImages.url), []).label("images"),
            func.coalesce(Users.full_name, "Deleted User").label("seller_name"),
        )
        .join(Items, Items.id == WatchLists.item_id)  # type: ignore
        .join(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .join(Users, Users.id == Items.seller_id, isouter=True)  # type: ignore
        .where(WatchLists.user_id == user_id)
        .group_by(WatchLists.id, Items.id, Users.id)  # type: ignore
        .order_by(desc(WatchLists.created_at))
    )
    watchlists = (await session.exec(stmt)).all()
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


async def getUsersWatchlistCount(session: AsyncSession, userId: UUID):
    stmt = select(func.count(WatchLists.id)).where(WatchLists.user_id == userId) #type: ignore
    resp = (await session.exec(stmt)).first()
    return resp
