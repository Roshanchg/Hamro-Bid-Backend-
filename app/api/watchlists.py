from uuid import UUID

from fastapi import APIRouter

import app.models.watchlists as wdb
from app.api.users import UserDep
from app.models.database import SessionDep
from app.models.tables import WatchLists

router = APIRouter()


@router.get("/")
async def getMyWatchlists(session: SessionDep, user: UserDep):
    watchlists = await wdb.getMyWatchlists(session=session, user_id=user.id)
    return watchlists


@router.post("/")
async def newWatchlist(session: SessionDep, user: UserDep, item_id: UUID):
    temp_wl = WatchLists(user_id=user.id, item_id=item_id)
    await wdb.addNewWatchlistWithCheck(session=session, watchlist=temp_wl)
    return {"success": True}


@router.delete("/")
async def removeWatchlist(session: SessionDep, user: UserDep, item_id: UUID):
    await wdb.removeWatchlistWithCheck(
        session=session, user_id=user.id, item_id=item_id
    )
    return {"success": True}
