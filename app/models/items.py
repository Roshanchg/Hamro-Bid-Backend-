from uuid import UUID

from fastapi import HTTPException
from sqlmodel import Session, asc, select

from app.models.tables import *


def getItems(session: Session, limit: int = 10, offset: int = 0):
    items = session.exec(
        select(Items).limit(limit).offset(offset).order_by(asc(Items.end_time))
    ).all()
    return items


def getBiddableItems(session: Session, limit: int = 10, offset: int = 0):
    items = session.exec(
        select(Items)
        .where(Items.end_time > datetime.now(timezone.utc))
        .limit(limit)
        .offset(offset)
        .order_by(asc(Items.end_time))
    ).all()
    return items


def getItemFromId(session: Session, id: UUID):
    item = session.get(Items, id)
    return item


def getItemFromSellerId(session: Session, seller_id: UUID):
    items = session.exec(
        select(Items).where(Items.seller_id == seller_id).order_by(asc(Items.end_time))
    ).all()
    return items


def getActiveSellerItem(session: Session, seller_id: UUID):
    items = session.exec(
        select(Items)
        .where(Items.seller_id == seller_id)
        .where(Items.end_time > datetime.now(timezone.utc))
        .order_by(asc(Items.end_time))
    ).all()
    return items


def getItemsOfCategory(
    session: Session, category: str | None, offset: int, limit: int = 10
):
    if category != None:
        items = session.exec(
            select(Items)
            .where(Items.category == category)
            .where(Items.end_time > datetime.now(timezone.utc))
            .order_by(asc(Items.end_time))
            .limit(limit)
            .offset(offset)
        ).all()
    else:
        items = session.exec(
            select(Items)
            .where(Items.end_time > datetime.now(timezone.utc))
            .order_by(asc(Items.end_time))
            .limit(limit)
            .offset(offset)
        ).all()
    return items


def addItem(session: Session, item: Items, images: list[str]):
    session.add(item)
    for i, val in enumerate(images):
        imageObj = ItemImages(item_id=item.id, url=val, position=i)
        session.add(imageObj)
    session.commit()
    session.refresh(item)
    return item


def removeItem(session: Session, item_id: UUID):
    item = getItemFromId(session=session, id=item_id)
    if item == None:
        return
    session.delete(item)
    session.commit()


def removeItemWithCheck(session: Session, item_id: UUID, user_id: UUID):
    item = getItemFromId(session=session, id=item_id)
    if item == None or item.seller_id != user_id:
        return False
    session.delete(item)
    session.commit()
    return True


def updateCurrentAmount(session: Session, item_id: UUID, user_id: UUID, amount: int):
    item = getItemFromId(session=session, id=item_id)
    if item == None:
        raise HTTPException(406, "Invalid Item")
    if item.seller_id == None:
        raise HTTPException(406, "No Seller Found, bidding closed")
    if item.seller_id == user_id:
        raise HTTPException(406, "Seller Not Allowed To Bid")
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
        session.refresh(item)
        session.commit()
        return newBid
    except Exception as e:
        session.rollback()
        print(e)
        raise HTTPException(500, "Server Error, couldnt process this request")
