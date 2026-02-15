import socketio
from jose import JWTError
from app.utils.auth import decode_token  # Importing your existing auth logic
from app.queries.user_queries import UserQueries
from app.queries.message_queries import MessageQueries
from app.models.message import MessageSchema
from app.db.database import is_token_blocked

class SocketController:
    @staticmethod
    async def authenticate_socket(sid: str, auth_data: dict, sio: socketio.AsyncServer):
        """
        Manually validates the token since we can't use Depends() here.
        """
        token = auth_data.get("token")
        if not token:
            print(f"Connection rejected {sid}: No token")
            return False

        try:
            # 1. Decode using your existing auth.py function
            payload = decode_token(token)
            
            # 2. Check logic similar to your get_current_user
            if payload.get("type") != "access":
                return False
                
            jti = payload.get("jti")
            if await is_token_blocked(jti):
                return False

            email = payload.get("sub")
            user = await UserQueries().find_user_by_email(email)
            
            if not user:
                return False

            # 3. Store user_id in the socket session
            # Assuming user['_id'] is an ObjectId, convert to str
            user_id = str(user["_id"])
            await sio.save_session(sid, {"user_id": user_id})

            # 4. Join a specific room for this user
            await sio.enter_room(sid, user_id)
            print(f"User {user_id} connected.")
            return True

        except JWTError:
            return False
        except Exception as e:
            print(f"Socket Auth Error: {e}")
            return False

    @staticmethod
    async def handle_message(sid: str, data: dict, sio: socketio.AsyncServer):
        """
        Processes a message: Validate -> Save to DB -> Emit to Recipient
        """
        session = await sio.get_session(sid)
        sender_id = session.get("user_id")

        if not sender_id:
            return {"error": "Unauthorized"}

        receiver_id = data.get("receiver_id")
        content = data.get("content")

        if not receiver_id or not content:
            return {"error": "Missing data"}

        # 1. Create Model
        message_model = MessageSchema(
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content
        )

        # 2. Save to DB (Persistence)
        saved_msg = await MessageQueries.create_message(message_model)
        
        # 3. Emit to Recipient (Real-time)
        # We send to the room named after the receiver_id
        await sio.emit(
            "receive_message", 
            saved_msg.model_dump(mode='json'), 
            room=receiver_id
        )

        # 4. Acknowledge sender
        return saved_msg.model_dump(mode='json')