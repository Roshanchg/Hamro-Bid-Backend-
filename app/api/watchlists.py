from uuid import UUID

from fastapi import APIRouter
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

import app.models.watchlists as wdb
from app.api.users import UserDep
from app.models.database import SessionDep
from app.models.tables import WatchLists

router = APIRouter()


@router.get("/")
async def getMyWatchlists(session: SessionDep, user: UserDep):
    rows = await wdb.getMyWatchlists(session=session, user_id=user.id)
    watchlists = [
        {
            "watchlist": wl,
            "item": item.model_dump(exclude={"reserve_bid", "current_bidder"}),
            "images": imgs,
            "seller_name": seller,
        }
        for wl, item, imgs, seller in rows
    ]
    return watchlists


@router.post("/")
async def newWatchlist(session: SessionDep, user: UserDep, item_id: UUID):
    try:
        temp_wl = WatchLists(user_id=user.id, item_id=item_id)
        await wdb.addNewWatchlistWithCheck(session=session, watchlist=temp_wl)
    except IntegrityError as e:
        raise HTTPException(406, "Already Watchlisted")
    return {"success": True}


@router.delete("/")
async def removeWatchlist(session: SessionDep, user: UserDep, item_id: UUID):
    await wdb.removeWatchlistWithCheck(
        session=session, user_id=user.id, item_id=item_id
    )
    return {"success": True}
