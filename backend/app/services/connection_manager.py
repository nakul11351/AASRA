from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):

        self.connections = {}

    async def connect(
        self,
        channel: str,
        websocket: WebSocket
    ):

        await websocket.accept()

        if channel not in self.connections:

            self.connections[channel] = set()

        self.connections[channel].add(websocket)

    def disconnect(
        self,
        channel: str,
        websocket: WebSocket
    ):

        connections = self.connections.get(channel)

        if connections:

            connections.discard(websocket)

            if not connections:

                self.connections.pop(channel, None)

    async def broadcast(
        self,
        channel: str,
        message: dict
    ):

        connections = self.connections.get(channel, set())

        disconnected = []

        for websocket in list(connections):

            try:

                await websocket.send_json(message)

            except Exception:

                disconnected.append(websocket)

        for websocket in disconnected:

            self.disconnect(
                channel,
                websocket
            )


manager = ConnectionManager()

