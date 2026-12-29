from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    WebSocket,
    WebSocketDisconnect,
)
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.websockets import WebSocketDisconnected

import app.models.bids as biddb
import app.models.ws as wsdb
from app.models.database import get_engine
from app.models.tables import Items
from app.services.ConnManager import manager
from app.services.session import validate_token

router = APIRouter()


async def get_ws_user(websocket: WebSocket) -> UUID | None:
    token = websocket.cookies.get("access_token")
    user_id = validate_token(token) if token else None
    return user_id


@router.websocket("/ws")
async def ws_endpoint(
    websocket: WebSocket,
    user_id: Annotated[UUID | None, Depends(get_ws_user)],
):
    if user_id is None:
        await websocket.accept()
        await websocket.close(4401)
        return
    await manager.connect(websocket)
    try:
        while True:
            msg = await websocket.receive_json()
            kind = msg.get("type")
            if kind == "subscribe":
                item_id = msg.get("item_id")
                if not item_id:
                    continue
                async with AsyncSession(get_engine()) as session:
                    item = await session.get(Items, UUID(item_id))
                    rows = await wsdb.getWSItems(session=session, item_id=item_id)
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
                if item is None:
                    await websocket.close(4404)
                    return
                await manager.subscribe(websocket, item_id)
                await manager.send_subscribed(websocket, item_id)
                await websocket.send_json({"type": "data", "item": items})
                count = 0
                async with AsyncSession(get_engine()) as session:
                    count = await biddb.getBidCountOfItem(
                        session=session, itemId=item_id
                    )
                await manager.publish(
                    {
                        "type": "watchers",
                        "watchers": await manager.watchers(item_id),
                        "bidders": count,
                    },
                    item_id,
                )
                print(f"SUBSCRIBED: {user_id}")
            elif kind == "ping":
                await manager.heartbeat(websocket)
                await websocket.send_json({"type": "pong"})
            elif kind == "unsubscribe":
                item_id = msg.get("item_id")
                if not item_id:
                    continue
                count = 0
                async with AsyncSession(get_engine()) as session:
                    count = await biddb.getBidCountOfItem(
                        session=session, itemId=item_id
                    )
                await manager.unsubscribe(websocket, item_id)
                await manager.send_unsubscribed(websocket, item_id)
                await manager.publish(
                    {
                        "type": "watchers",
                        "watchers": await manager.watchers(item_id),
                        "bidders": count,
                    },
                    item_id,
                )
                print(f"UNSUBSCRIBED: {user_id}")

    except (WebSocketDisconnect, WebSocketDisconnected):
        pass
    finally:
        await manager.disconnect(websocket)
