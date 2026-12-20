from uuid import UUID

from fastapi import HTTPException
from sqlmodel import asc, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import *


async def getItems(session: AsyncSession, limit: int = 10, offset: int = 0):
    items = (
        await session.exec(
            select(Items).limit(limit).offset(offset).order_by(asc(Items.end_time))
        )
    ).all()
    return items


async def getBiddableItems(session: AsyncSession, limit: int = 10, offset: int = 0):
    items = (
        await session.exec(
            select(Items)
            .where(Items.end_time > datetime.now(timezone.utc))
            .limit(limit)
            .offset(offset)
            .order_by(asc(Items.end_time))
        )
    ).all()
    return items


async def getItemFromId(session: AsyncSession, id: UUID):
    item = await session.get(Items, id)
    return item


async def getItemFromSellerId(session: AsyncSession, seller_id: UUID):
    items = (
        await session.exec(
            select(Items)
            .where(Items.seller_id == seller_id)
            .order_by(asc(Items.end_time))
        )
    ).all()
    return items


async def getActiveSellerItem(session: AsyncSession, seller_id: UUID):
    items = (
        await session.exec(
            select(Items)
            .where(Items.seller_id == seller_id)
            .where(Items.end_time > datetime.now(timezone.utc))
            .order_by(asc(Items.end_time))
        )
    ).all()
    return items


async def getItemsOfCategory(
    session: AsyncSession,
    category: str | None,
    offset: int,
    limit: int = 10,
):
    if category != None:
        items = (
            await session.exec(
                select(Items)
                .where(Items.category == category)
                .where(Items.end_time > datetime.now(timezone.utc))
                .order_by(asc(Items.end_time))
                .limit(limit)
                .offset(offset)
            )
        ).all()
    else:
        items = (
            await session.exec(
                select(Items)
                .where(Items.end_time > datetime.now(timezone.utc))
                .order_by(asc(Items.end_time))
                .limit(limit)
                .offset(offset)
            )
        ).all()
    return items


async def getBiddableItemsOfCategory(
    session: AsyncSession,
    user: Users,
    category: str | None,
    offset: int,
    limit: int = 10,
):
    if category != None:
        items = (
            await session.exec(
                select(Items)
                .where(Items.seller_id != user.id)
                .where(Items.category == category)
                .where(Items.end_time > datetime.now(timezone.utc))
                .order_by(asc(Items.end_time))
                .limit(limit)
                .offset(offset)
            )
        ).all()
    else:
        items = (
            await session.exec(
                select(Items)
                .where(Items.end_time > datetime.now(timezone.utc))
                .where(Items.seller_id != user.id)
                .order_by(asc(Items.end_time))
                .limit(limit)
                .offset(offset)
            )
        ).all()
    return items


async def addItem(session: AsyncSession, item: Items, images: list[str]):
    session.add(item)
    await session.flush()
    for i, val in enumerate(images):
        imageObj = ItemImages(item_id=item.id, url=val, position=i)
        session.add(imageObj)
    await session.commit()
    await session.refresh(item)
    return item


async def removeItem(session: AsyncSession, item_id: UUID):
    item = await getItemFromId(session=session, id=item_id)
    if item == None:
        return
    await session.delete(item)
    await session.commit()


async def removeItemWithCheck(session: AsyncSession, item_id: UUID, user_id: UUID):
    item = await getItemFromId(session=session, id=item_id)
    if item == None or item.seller_id != user_id:
        return False
    await session.delete(item)
    await session.commit()
    return True


async def updateCurrentAmount(
    session: AsyncSession, item_id: UUID, user_id: UUID, amount: int
):
    item = (
        await session.exec(select(Items).where(Items.id == item_id).with_for_update())
    ).one_or_none()
    if item == None:
        raise HTTPException(406, "Invalid Item")
    if item.seller_id == None:
        raise HTTPException(406, "No Seller Found, bidding closed")
    if item.seller_id == user_id:
        raise HTTPException(406, "Seller Not Allowed To Bid")
    if item.end_time <= datetime.now(timezone.utc):
        raise HTTPException(406, "Bid Closed for this item")
    if item.current_price != None and item.current_price >= amount:
        raise HTTPException(406, "Bid amount is not higher than current top")

    cp = (
        item.current_price
        if item.current_price != None
        else item.starting_bid - item.increment_amount
    )

    if amount < cp + item.increment_amount:
        raise HTTPException(406, "Insufficient Increment")
    if item.current_bidder == user_id:
        raise HTTPException(
            406, "You are the top bidder, you cannot bid until you are not top"
        )

    try:
        newBid = Bid(user_id=user_id, item_id=item_id, amount=amount)
        session.add(newBid)
        item.current_price = amount
        item.current_bidder = user_id
        await session.commit()
        await session.refresh(newBid)
        return newBid
    except Exception as e:
        await session.rollback()
        print(e)
        raise HTTPException(500, "Server Error, couldnt process this request")
