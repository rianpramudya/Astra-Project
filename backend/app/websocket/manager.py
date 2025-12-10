# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/websocket/manager.py

from typing import List, Dict
from starlette.websockets import WebSocket, WebSocketDisconnect
import json
import asyncio

class ConnectionManager:
    """Manajer untuk koneksi WebSocket real-time (SDD point 5.1)."""
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        async with self.connection_lock:
            self.active_connections.append(websocket)
        print(f"WS Client connected: {websocket.client}")

    # PERBAIKAN: Mengubah 'def' menjadi 'async def' karena menggunakan 'async with'
    async def disconnect(self, websocket: WebSocket):
        async with self.connection_lock:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
        print(f"WS Client disconnected: {websocket.client}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: Dict):
        """Broadcast event (scan/movement/alert) ke semua client aktif (SDD point 5.1)."""
        message_json = json.dumps(message)
        dead_connections = []
        
        async with self.connection_lock:
            for connection in self.active_connections:
                try:
                    await connection.send_text(message_json)
                except WebSocketDisconnect:
                    dead_connections.append(connection)
                except RuntimeError as e:
                    # Handle jika koneksi sudah tertutup
                    if "Cannot call send_text" in str(e):
                        dead_connections.append(connection)
                    else:
                        print(f"Error sending broadcast: {e}")
                except Exception:
                    dead_connections.append(connection)

            # Hapus koneksi yang sudah mati
            for connection in dead_connections:
                if connection in self.active_connections:
                    self.active_connections.remove(connection)

manager = ConnectionManager()