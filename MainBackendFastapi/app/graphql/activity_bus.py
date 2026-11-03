import asyncio
from collections import defaultdict
from typing import Any, AsyncIterator


class RoomActivityBus:
    def __init__(self) -> None:
        self._subscribers: dict[int, set[asyncio.Queue[dict[str, Any]]]] = defaultdict(set)

    async def publish(self, event: dict[str, Any]) -> None:
        for queue in tuple(self._subscribers[event["room_id"]]):
            await queue.put(event)

    async def subscribe(self, room_id: int) -> AsyncIterator[dict[str, Any]]:
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._subscribers[room_id].add(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._subscribers[room_id].discard(queue)
            if not self._subscribers[room_id]:
                self._subscribers.pop(room_id, None)


room_activity_bus = RoomActivityBus()
