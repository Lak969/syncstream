import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")
print("USING:", MONGO_URL)

client = AsyncIOMotorClient(MONGO_URL)

database = client.shopify_sync_db
posts_collection = database.posts

async def create_indexes():
    await posts_collection.create_index("post_id", unique=True)
