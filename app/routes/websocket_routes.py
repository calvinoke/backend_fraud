from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..services.websocket_manager import manager
from ..core.security import get_current_user

router = APIRouter()

@router.websocket("/ws/{token}")
async def websocket_endpoint(websocket: WebSocket, token: str):
    # Accept WebSocket connection
    await websocket.accept()
    
    try:
        # Decode user from token
        username = get_current_user(token)
        await manager.connect(username, websocket)
        
        while True:
            await websocket.receive_text()  # keep connection alive
    except WebSocketDisconnect:
        manager.disconnect(username, websocket)
    except Exception:
        # If token invalid or other error, close connection
        await websocket.close(code=1008)