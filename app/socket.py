import socketio
from app.controllers.socket_controller import SocketController

# Create Server
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio)

@sio.event
async def connect(sid, environ, auth):
    # Pass 'auth' dictionary which should contain {'token': '...'}
    is_valid = await SocketController.authenticate_socket(sid, auth, sio)
    if not is_valid:
        return False  # Reject connection

@sio.event
async def disconnect(sid):
    print(f"Disconnected: {sid}")

@sio.event
async def send_message(sid, data):
    return await SocketController.handle_message(sid, data, sio)