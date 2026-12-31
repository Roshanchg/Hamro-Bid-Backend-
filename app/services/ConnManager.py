import asyncio
import json
import time
from collections import defaultdict
from uuid import uuid4

from fastapi import WebSocket

from app.services.redisClient import redis

BIDS_CHANNEL = "bids"
PRESENCE_TTL = 30


class ConnectionManager:
    def __init__(self):
        self.connections: dict[str, set[WebSocket]] = defaultdict(set)
        self.ws_items: dict[WebSocket, set[str]] = defaultdict(set)
        self._ws_ids: dict[WebSocket, str] = {}
        self._listen_task: asyncio.Task | None = None

    async def start(self):
        if self._listen_task is None or self._listen_task.done():
            self._listen_task = asyncio.create_task(self._listen())

    async def stop(self):
        if self._listen_task:
            self._listen_task.cancel()
            try:
                await self._listen_task
            except asyncio.CancelledError:
                pass

    async def _listen(self):
        while True:
            pubsub = redis.pubsub()
            try:
                await pubsub.subscribe(BIDS_CHANNEL)
                while True:
                    msg = await pubsub.get_message(
                        ignore_subscribe_messages=True, timeout=30.0
                    )
                    if msg is None:
                        continue
                    try:
                        event = json.loads(msg["data"])
                    except Exception:
                        continue
                    await self._fanout(event)
            except asyncio.CancelledError:
                raise
            except Exception as e:
                print("REDIS listen error: ", repr(e))
                await asyncio.sleep(1)
            finally:
                try:
                    await pubsub.aclose()
                except Exception:
                    pass

    async def _fanout(self, payload: dict):
        item_id = payload.get("item_id")
        event = payload.get("event")
        if not item_id or not isinstance(event, dict):
            return
        for ws in list(self.connections.get(item_id, ())):
            try:
                await ws.send_json(event)
            except Exception:
                self.connections[item_id].discard(ws)
                self.ws_items[ws].discard(item_id)
                if not self.connections[item_id]:
                    self.connections.pop(item_id, None)

    async def publish(self, event: dict, item_id: str):
        try:
            await redis.publish(
                BIDS_CHANNEL, json.dumps({"item_id": item_id, "event": event})
            )
        except Exception:
            pass

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self._ws_ids[websocket] = uuid4().hex

    async def subscribe(self, websocket: WebSocket, item_id: str):
        self.connections[item_id].add(websocket)
        self.ws_items[websocket].add(item_id)
        print("SUBSCRIBING : ", item_id)
        await redis.zadd(f"presence:{item_id}", {self._ws_ids[websocket]: time.time()})
        await redis.expire(f"presence:{item_id}", PRESENCE_TTL * 2)

    async def unsubscribe(self, websocket: WebSocket, item_id: str):
        self.connections[item_id].discard(websocket)
        self.ws_items[websocket].discard(item_id)
        ws_id = self._ws_ids.get(websocket)
        if ws_id:
            await redis.zrem(f"presence:{item_id}", ws_id)
        if not self.connections[item_id]:
            self.connections.pop(item_id, None)

    async def send_subscribed(self, websocket: WebSocket, item_id: str):
        await self.send_personal_message(
            message={"type": "subscribed", "item_id": item_id}, websocket=websocket
        )

    async def send_unsubscribed(self, websocket: WebSocket, item_id: str):
        await self.send_personal_message(
            message={"type": "unsubscribed", "item_id": item_id}, websocket=websocket
        )

    async def disconnect(self, websocket: WebSocket):
        for item_id in list(self.ws_items.get(websocket, ())):
            await self.unsubscribe(websocket, item_id)
        self.ws_items.pop(websocket, None)
        self._ws_ids.pop(websocket, None)

    async def heartbeat(self, websocket: WebSocket):
        ws_id = self._ws_ids.get(websocket)
        if not ws_id:
            return
        now = time.time()
        for item_id in self.ws_items.get(websocket, ()):
            await redis.zadd(f"presence:{item_id}", {ws_id: now})

    async def watchers(self, item_id: str) -> int:
        key = f"presence:{item_id}"
        await redis.zremrangebyscore(key, 0, time.time() - PRESENCE_TTL)
        return int(await redis.zcard(key))

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)


manager = ConnectionManager()
