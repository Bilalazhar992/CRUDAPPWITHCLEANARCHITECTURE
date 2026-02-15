from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from datetime import datetime

class Database:
    client: AsyncIOMotorClient = None # type: ignore

db = Database()

async def get_database():
    """Dependency to get the specific database instance"""
    return db.client[settings.MONGO_INITDB_DATABASE]

async def connect_to_mongo():
    """Initialize connection to MongoDB Compass"""
    try:
        db.client = AsyncIOMotorClient(settings.DATABASE_URL)
        # Send a ping to confirm a successful connection
        await db.client.admin.command('ping')
        print("✅ Successfully connected to MongoDB Compass")
        
        # Create indexes for token blocklist and refresh tokens
        database = await get_database()
        
        # Token blocklist indexes (for automatic cleanup)
        await database["token_blocklist"].create_index("expires_at", expireAfterSeconds=0)
        await database["token_blocklist"].create_index("jti", unique=True)
        
        # Refresh token indexes
        await database["refresh_tokens"].create_index("expires_at", expireAfterSeconds=0)
        await database["refresh_tokens"].create_index("jti", unique=True)
        await database["refresh_tokens"].create_index("user_email")

        await database["messages"].create_index([("sender_id", 1), ("receiver_id", 1), ("created_at", -1)])

        # User indexes
        await database["users"].create_index("email", unique=True)
        await database["users"].create_index("username", unique=True)

        # Review indexes
        await database["reviews"].create_index("book_id")
        await database["reviews"].create_index("user_id")

        # Tag indexes
        await database["tags"].create_index("name", unique=True)
        
        print("✅ Database indexes created successfully")
    except Exception as e:
        print(f"❌ Could not connect to MongoDB: {e}")
        raise e

async def close_mongo_connection():
    """Close connection"""
    db.client.close()
    print("🔒 MongoDB connection closed")

# --- Token Blocklist Functions (MongoDB-based) ---

async def add_token_to_blocklist(jti: str, expires_at: datetime):
    """
    Add a token's JTI to the blocklist in MongoDB.
    The token will be automatically removed after expiration.
    """
    database = await get_database()
    await database["token_blocklist"].insert_one({
        "jti": jti,
        "blocked_at": datetime.now(),
        "expires_at": expires_at
    })

async def is_token_blocked(jti: str) -> bool:
    """
    Check if a token's JTI is in the blocklist.
    Also cleans up expired tokens.
    """
    database = await get_database()
    
    # Clean up expired tokens first
    await database["token_blocklist"].delete_many({
        "expires_at": {"$lt": datetime.now()}
    })
    
    # Check if this JTI is blocked
    result = await database["token_blocklist"].find_one({"jti": jti})
    return result is not None

# --- Refresh Token Storage Functions ---

async def store_refresh_token(user_email: str, jti: str, expires_at: datetime):
    """
    Store a refresh token in MongoDB.
    Each user can have multiple active refresh tokens (different devices).
    """
    database = await get_database()
    await database["refresh_tokens"].insert_one({
        "user_email": user_email,
        "jti": jti,
        "created_at": datetime.now(),
        "expires_at": expires_at,
        "is_revoked": False
    })

async def is_refresh_token_valid(jti: str) -> bool:
    """
    Check if a refresh token is valid (exists and not revoked).
    """
    database = await get_database()
    
    # Clean up expired tokens
    await database["refresh_tokens"].delete_many({
        "expires_at": {"$lt": datetime.now()}
    })
    
    # Check if token exists and is not revoked
    token = await database["refresh_tokens"].find_one({
        "jti": jti,
        "is_revoked": False,
        "expires_at": {"$gt": datetime.now()}
    })
    
    return token is not None

async def revoke_refresh_token(jti: str):
    """
    Revoke a specific refresh token.
    """
    database = await get_database()
    await database["refresh_tokens"].update_one(
        {"jti": jti},
        {"$set": {"is_revoked": True}}
    )

