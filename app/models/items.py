from os import name
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.sql.functions import coalesce
from sqlmodel import asc, desc, func, outerjoin, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.tables import *


async def getItems(session: AsyncSession, limit: int = 10, offset: int = 0):
    items = (
        await session.exec(
            select(Items).limit(limit).offset(offset).order_by(asc(Items.end_time))
        )
    ).all()
    return items


async def getBiddableItems(
    session: AsyncSession,
    limit: int = 10,
    offset: int = 0,
):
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


async def getPrettyItemFromId(session: AsyncSession, id: UUID):
    stmt = (
        select(
            Items,
            func.coalesce(Users.full_name, "Deleted User").label("seller_name"),
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
        )
        .join(Users, Users.id == Items.seller_id, isouter=True)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Items.id == id)
        .group_by(Items.id, Users.full_name)  # type: ignore
    )
    row = (await session.exec(stmt)).first()
    return row


async def getItemFromSellerId(session: AsyncSession, seller_id: UUID):
    stmt = (
        select(
            Items,
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
        )
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Items.seller_id == seller_id)
        .group_by(Items.id)  # type: ignore
        .order_by(asc(Items.end_time))
    )
    rows = (await session.exec(stmt)).all()
    return rows


async def getActiveSellerItem(session: AsyncSession, seller_id: UUID):
    stmt = (
        select(
            Items,
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
        )
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Items.seller_id == seller_id)
        .where(Items.end_time > datetime.now(timezone.utc))
        .group_by(Items.id)  # type: ignore
        .order_by(asc(Items.end_time))
    )
    items = (await session.exec(stmt)).all()
    return items


async def getItemsOfCategory(
    session: AsyncSession,
    category: str | None,
    q: str,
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
    category: ItemCategory | None,
    offset: int,
    q: str | None,
    limit: int = 10,
):
    stmt = (
        select(
            Items,
            func.coalesce(Users.full_name, "Deleted User").label("seller_name"),
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
        )
        .join(Users, Users.id == Items.seller_id, isouter=True)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Items.seller_id != user.id)
        .where(Items.end_time > datetime.now(timezone.utc))
        .group_by(Items.id, Users.full_name)  # type: ignore
        .order_by(asc(Items.end_time))
    )

    if category != None:
        print("HAS CAT")
        stmt = stmt.where(Items.category == category)
    if q:
        term = q.strip()
        if term:
            print(term)
            stmt = stmt.where(Items.title.icontains(term, autoescape=True))  # type: ignore
    items = (await session.exec(stmt)).all()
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


async def getUsersListingCount(session: AsyncSession, userId: UUID):
    stmt = select(func.count(Items.id)).where(  # type: ignore
        Items.seller_id == userId, Items.end_time > datetime.now(timezone.utc)
    )
    resp = (await session.exec(stmt)).first()
    return resp


async def getUsersWinCount(session: AsyncSession, userId: UUID):
    stmt = select(func.count(Items.id)).where(  # type: ignore
        Items.current_bidder == userId,
        Items.end_time <= datetime.now(timezone.utc),
        Items.reserve_bid <= Items.current_price,  # type: ignore
    )
    resp = (await session.exec(stmt)).first()
    return resp


async def getUserWins(session: AsyncSession, userId: UUID):
    stmt = (
        select(
            Items,
            func.coalesce(Users.full_name, "Deleted User").label("seller_name"),
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
        )
        .join(Users, Users.id == Items.seller_id, isouter=True)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(Items.seller_id != userId)
        .where(
            Items.current_bidder == userId,
            Items.end_time <= datetime.now(timezone.utc),
            Items.reserve_bid <= Items.current_price,  # type: ignore
        )
        .group_by(Items.id, Users.full_name)  # type: ignore
        .order_by(asc(Items.end_time))
    )
    resp = (await session.exec(stmt)).all()
    return resp


async def getUserLosses(session: AsyncSession, userId: UUID):
    stmt = (
        select(
            Items,
            func.coalesce(Users.full_name, "Deleted User").label("seller_name"),
            func.coalesce(
                func.array_agg(ItemImages.url).filter(ItemImages.id.is_not(None)),  # type: ignore
                [],
            ).label("images"),
            func.max(Bid.amount).label("my_top_bid"),
        )
        .join(Users, Users.id == Items.seller_id, isouter=True)  # type: ignore
        .join(Bid, Bid.item_id == Items.id)  # type: ignore
        .outerjoin(ItemImages, ItemImages.item_id == Items.id)  # type: ignore
        .where(
            Bid.user_id == userId,
            Items.end_time <= datetime.now(timezone.utc),
            Items.reserve_bid <= Items.current_price,  # type: ignore
            Items.current_bidder != userId,
        )
        .group_by(Items.id, Users.full_name)  # type: ignore
        .order_by(desc(Items.end_time))
    )
    resp = (await session.exec(stmt)).all()
    return resp
