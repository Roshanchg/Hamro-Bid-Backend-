from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRouter
from fastapi.websockets import WebSocket, WebSocketDisconnect
from fastapi_mail import NameEmail

import app.models.bids as biddb
import app.models.items as itemdb
import app.services.session as ses
from app.api.users import UserDep
from app.models.database import SessionDep
from app.models.tables import Users
from app.schemas.email import EmailSchema
from app.services.mailing import send_mail

router = APIRouter()


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


conn_manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket, user: Annotated[Users, Depends(ses.get_current_user_ws)]
):
    await conn_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await conn_manager.send_message(f"You wrote: {data}", websocket)
            await conn_manager.broadcast(f"Client #{user.full_name} says: {data}")
    except WebSocketDisconnect:
        conn_manager.disconnect(websocket)
        await conn_manager.broadcast(f"Client #{user.full_name} left the chat")


@router.get("/test")
async def get():

    email = EmailSchema(email=[NameEmail(name="", email="chgroshan6@gmail.com")])
    await send_mail(email)
    return {"test": "yo"}


@router.post("/{item_id}/bid")
async def placeBid(user: UserDep, session: SessionDep, item_id: UUID, amount: int):
    await itemdb.updateCurrentAmount(
        session=session, item_id=item_id, user_id=user.id, amount=amount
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
