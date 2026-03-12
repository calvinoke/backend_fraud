from fastapi import WebSocket

class UserConnectionManager:

    def __init__(self):
        self.active_connections = {}

    async def connect(self, username: str, websocket: WebSocket):

        await websocket.accept()

        if username not in self.active_connections:
            self.active_connections[username] = []

        self.active_connections[username].append(websocket)

    def disconnect(self, username: str, websocket: WebSocket):

        self.active_connections[username].remove(websocket)

    async def send_personal_message(self, username: str, message: dict):

        if username in self.active_connections:

            for ws in self.active_connections[username]:
                await ws.send_json(message)


manager = UserConnectionManager()