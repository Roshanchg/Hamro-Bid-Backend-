from logging import log
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Query,
    WebSocket,
    WebSocketDisconnect,
    WebSocketException,
)
from starlette.websockets import WebSocketDisconnected

from app.api.users import UserDep
from app.models.database import SessionDep
from app.services.session import validate_token

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


async def get_ws_user(websocket: WebSocket) -> UUID | None:
    token = websocket.cookies.get("access_token")
    user_id = validate_token(token) if token else None
    return user_id


@router.websocket("/ws")
async def ws_endpoint(
    websocket: WebSocket,
    session: SessionDep,
    user_id: Annotated[UUID | None, Depends(get_ws_user)],
):
    if user_id is None:
        await websocket.accept()
        await websocket.close(4401)
        return
    await manager.connect(websocket)
    try:
        while True:
            await manager.send_personal_message(f"HELLO", websocket)
            data = await websocket.receive_text()
            print(data)
            await manager.send_personal_message(f"You wrote: {data}", websocket)
            await manager.broadcast(f"Client {user_id} sent: {data}")
    except (WebSocketDisconnect, WebSocketDisconnected):
        pass
    finally:
        manager.disconnect(websocket)
