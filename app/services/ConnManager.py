from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.connections: dict[str, set[WebSocket]] = defaultdict(set)
        self.ws_items: dict[WebSocket, set[str]] = defaultdict(set)

    async def connect(self, websocket: WebSocket):
        await websocket.accept()

    def subscribe(self, websocket: WebSocket, item_id: str):
        self.connections[item_id].add(websocket)
        self.ws_items[websocket].add(item_id)

    def unsubscribe(self, websocket: WebSocket, item_id: str):
        items = self.ws_items.get(websocket)
        conns = self.connections.get(item_id)
        if items is None or conns is None:
            return
        items.discard(item_id)
        conns.discard(websocket)
        if not conns:
            self.connections.pop(item_id)

    async def send_subscribed(self, websocket: WebSocket, item_id: str):
        await self.send_personal_message(
            message={"type": "subscribed", "item_id": item_id}, websocket=websocket
        )

    async def send_unsubscribed(self, websocket: WebSocket, item_id: str):
        await self.send_personal_message(
            message={"type": "unsubscribed", "item_id": item_id}, websocket=websocket
        )

    def disconnect(self, websocket: WebSocket):
        item_ids: set[str] = self.ws_items[websocket]
        for item in item_ids:
            sockets = self.connections.get(item)
            if sockets is None:
                continue
            sockets.discard(websocket)
            if not sockets:
                self.connections.pop(item, None)

        self.ws_items.pop(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

    async def fanout(self, event: dict, item_id: str):
        sockets = self.connections.get(item_id)
        if sockets is None:
            return
        for socket in sockets:
            try:
                await socket.send_json(data=event)
            except Exception:
                self.connections[item_id].discard(socket)

    def watchers(self, item_id: str):
        sockets = self.connections.get(item_id)
        if not sockets:
            return 0
        return len(sockets)


manager = ConnectionManager()
