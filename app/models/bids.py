from uuid import UUID

from sqlmodel import Session, desc, select

from app.models.tables import Bid


def getAllBids(session: Session, offset: int = 0, limit: int = 10):
    bids = session.exec(select(Bid).offset(offset).limit(limit)).all()
    return bids


def getBidFromId(session: Session, bidId: UUID):
    bid = session.get(Bid, bidId)
    return bid


def getTopBidsOfItem(session: Session, itemId: UUID):
    bids = session.exec(
        select(Bid).where(Bid.item_id == itemId).order_by(desc(Bid.amount)).limit(5)
    ).all()
    return bids


def getTopBid(session: Session, itemId: UUID):
    bid = session.exec(
        select(Bid).where(Bid.item_id == itemId).order_by(desc(Bid.amount)).limit(5)
    ).first()
    return bid


def insertBidWOCommit(session: Session, bid: Bid):
    session.add(bid)


def removeBid(session: Session, bidId: UUID):
    bid = getBidFromId(session=session, bidId=bidId)
    if bid == None:
        return
    session.delete(bid)
    session.commit()
