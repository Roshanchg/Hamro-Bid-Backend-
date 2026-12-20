from uuid import UUID

from sqlmodel import desc, func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import Bid, Items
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


async def getUserBids(session: AsyncSession, userId: UUID):
    bids = (
        await session.exec(
            select(Bid).where(Bid.user_id == userId).order_by(desc(Bid.created_at))
        )
    ).all()
    return bids


async def getUsersBiddedItems(session: AsyncSession, userId: UUID):
    subq = (
        select(
            Bid.item_id.label("item_id"),  # type: ignore
            Bid.amount.label("my_top_bid"),  # type: ignore
            func.row_number()
            .over(partition_by=Bid.item_id, order_by=desc(Bid.amount))  # type: ignore
            .label("rn"),
        )
        .where(Bid.user_id == userId)
        .subquery()
    )
    stmt = (
        select(Items, subq.c.my_top_bid)
        .join(subq, Items.id == subq.c.item_id)  # type: ignore
        .where(subq.c.rn == 1)
    )  # type: ignore
    rows = (await session.exec(stmt)).all()
    items = [
        {
            "item": item.model_dump(exclude={"current_bidder", "reserve_bid"}),
            "my_top_bid": top,
        }
        for item, top in rows
    ]

    return items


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
