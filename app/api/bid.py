import json
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.exceptions import HTTPException
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRouter
from fastapi.websockets import WebSocket, WebSocketDisconnect
from fastapi_mail import NameEmail
from sqlmodel.ext.asyncio.session import AsyncSession

import app.models.bids as biddb
import app.models.items as itemdb
import app.models.ws as wsdb
import app.services.session as ses
from app.api.users import UserDep
from app.models.database import SessionDep, get_engine
from app.models.tables import Items, Users
from app.schemas.email import EmailSchema
from app.services.ConnManager import manager
from app.services.mailing import send_mail

router = APIRouter()


@router.get("/test/{item_id}")
async def get(session: SessionDep, item_id: UUID):
    rows = await wsdb.getWSItems(session=session, item_id=str(item_id))
    items = [
        {
            "bid": bid,
            "amount": amount,
            "created_at": created_at,
            "uid": uid,
            "full_name": full_name,
            "current_price": current_price,
        }
        for bid, amount, created_at, uid, full_name, current_price in rows
    ]
    return items
    # email = EmailSchema(email=[NameEmail(name="", email="chgroshan6@gmail.com")])
    # await send_mail(email)

    return {"test": "yo"}


@router.post("/{item_id}/bid")
async def placeBid(user: UserDep, session: SessionDep, item_id: UUID, amount: int):
    bid = await itemdb.updateCurrentAmount(
        session=session, item_id=item_id, user_id=user.id, amount=amount
    )
    item = await session.get(Items, item_id)
    if not item:
        raise HTTPException(406,"Item Doesnot Exist")
    rows = await wsdb.getWSItems(session=session, item_id=str(item_id))
    items = [
        {
            "bid": str(bid),
            "amount": amount,
            "created_at": str(created_at),
            "uid": str(uid),
            "full_name": full_name,
            "current_price": current_price,
        }
        for bid, amount, created_at, uid, full_name, current_price in rows
    ]

    await manager.fanout({"type": "data", "item": items}, item_id=str(item_id))
    count = 0
    async with AsyncSession(get_engine()) as session:
        count = await biddb.getBidCountOfItem(session=session, itemId=item_id)
    await manager.fanout(
        {
            "type": "watchers",
            "watchers": manager.watchers(str(item_id)),
            "bidders": count,
        },
        str(item_id),
    )
    return {"success": True}


@router.get("/mybids")
async def getUserItemBids(user: UserDep, session: SessionDep):
    bids = await biddb.getUsersBiddedItems(session=session, userId=user.id)
    return bids


@router.get("/myActivebids")
async def getUserActiveItemBids(user: UserDep, session: SessionDep):
    bids = await biddb.getUsersActiveBiddedItems(session=session, userId=user.id)
    return bids
