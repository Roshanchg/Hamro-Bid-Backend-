from uuid import UUID

from sqlmodel import desc, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import Bid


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
