from datetime import datetime, timezone
from uuid import UUID

from sqlmodel import asc, desc, distinct, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import Bid, ItemImages, Items
from app.schemas.items import ItemPublic


async def getAllBids(session: AsyncSession, offset: int = 0, limit: int = 10):
    bids = (await session.exec(select(Bid).offset(offset).limit(limit))).all()
    return bids


async def getBidFromId(session: AsyncSession, bidId: UUID):
    bid = await session.get(Bid, bidId)
    return bid


async def getTopBidsOfItem(session: AsyncSession, itemId: UUID):
    bids = (
        await session.exec(
            select(Bid).where(Bid.item_id == itemId).order_by(desc(Bid.amount)).limit(5)
        )
    ).all()
    return bids


async def getBidCountOfItem(session: AsyncSession, itemId: UUID):
    count = (
        await session.exec(
            select(func.count(Bid.id)).where(Bid.item_id == itemId)  # type: ignore
        )
    ).first()
    return count 


async def getUserBids(session: AsyncSession, userId: UUID):
    bids = (
        await session.exec(
            select(Bid).where(Bid.user_id == userId).order_by(desc(Bid.created_at))
        )
    ).all()
    return bids


async def getUsersBiddedItems(session: AsyncSession, userId: UUID):

    stmt = (
        select(
            Items,
            func.coalesce(
                func.array_agg(distinct(ItemImages.url)),
                [],
            ).label("images"),
            func.max(Bid.amount).label("my_top_bid"),
        )
        .join(Bid, Bid.item_id == Items.id)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Bid.user_id == userId)
        .group_by(Items.id)  # type: ignore
        .order_by(asc(Items.end_time))
    )

    rows = (await session.exec(stmt)).all()
    items = [
        {
            "item": item.model_dump(exclude={"current_bidder", "reserve_bid"}),
            "images": images,
            "my_top_bid": top,
        }
        for item, images, top in rows
    ]

    return items


async def getUsersActiveBiddedItems(session: AsyncSession, userId: UUID):

    stmt = (
        select(
            Items,
            func.coalesce(
                func.array_agg(distinct(ItemImages.url)),
                [],
            ).label("images"),
            func.max(Bid.amount).label("my_top_bid"),
        )
        .join(Bid, Bid.item_id == Items.id)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(
            Bid.user_id == userId,
            Items.end_time >= datetime.now(timezone.utc),
            Items.current_price >= Items.reserve_bid,  # type: ignore
        )  # type: ignore
        .group_by(Items.id)  # type: ignore
        .order_by(asc(Items.end_time))
    )

    rows = (await session.exec(stmt)).all()
    items = [
        {
            "item": item.model_dump(exclude={"current_bidder", "reserve_bid"}),
            "images": images,
            "my_top_bid": top,
        }
        for item, images, top in rows
    ]

    return items


async def getUserBidItemCount(session: AsyncSession, userId: UUID):
    stmt = (
        select(func.count(func.distinct(Bid.item_id)))
        .join(Items, Bid.item_id == Items.id)  # type: ignore
        .where(Bid.user_id == userId, Items.end_time > datetime.now(timezone.utc))
    )
    bidsCount = (await session.exec(stmt)).first()
    return bidsCount


async def getTopBid(session: AsyncSession, itemId: UUID):
    bid = (
        await session.exec(
            select(Bid).where(Bid.item_id == itemId).order_by(desc(Bid.amount)).limit(5)
        )
    ).first()
    return bid


async def insertBidWOCommit(session: AsyncSession, bid: Bid):
    session.add(bid)


async def removeBid(session: AsyncSession, bidId: UUID):
    bid = await getBidFromId(session=session, bidId=bidId)
    if bid == None:
        return
    await session.delete(bid)
    await session.commit()
