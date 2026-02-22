from fastapi import FastAPI
from app.database import database
from app.database import posts_collection
import httpx
from app.models import PostModel
from app.database import create_indexes
from pymongo import UpdateOne
from contextlib import asynccontextmanager
from fastapi import Query
from typing import Optional
from math import ceil
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_indexes()
    await posts_collection.create_index("user_id")
    await posts_collection.create_index("created_at")
    yield

app = FastAPI(lifespan=lifespan)




@app.get("/")
async def root():
    return {"message": "API is working"}

@app.get("/test-db")
async def test_db():
    try:
        collections = await database.list_collection_names()
        return {"collections":collections}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    


@app.get("/posts")
async def get_posts(
    user_id: Optional[int]=None,
    page: int = Query(1, ge = 1),
    limit: int = Query(10,ge=1, le=100),
    sort_by: str = Query("created_at"),
    order: str = Query("desc")
):
    
    skip = (page-1)*limit

    query={}

    if user_id is not None:
        query["user_id"]=user_id

    total = await posts_collection.count_documents(query)
    total_pages = ceil(total/limit) if total > 0 else 1
    sort_direction = -1 if order.lower() == "desc" else 1 
    cursor = posts_collection.find(query).sort(sort_by, sort_direction).skip(skip).limit(limit)
    posts= await cursor.to_list(length=limit)
    
    for post in posts:
        post["_id"] = str(post["_id"])

    return{
        "total":total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "data": posts
    }

@app.get("/sync-posts")
async def sync_posts():
    logger.info("Sync Started")
    url = "https://jsonplaceholder.typicode.com/posts"

    async with httpx.AsyncClient() as client:
        response = await client.get(url)
    
    raw_data = response.json()

    operations=[]

    for item in raw_data:
        try:
            post = PostModel(
                user_id = item["userId"],
                post_id = item["id"],
                title=item["title"],
                body=item["body"]
            )
            operations.append(
                UpdateOne(
                {"post_id": post.post_id},
                {"$set":post.model_dump()},
                upsert=True)
            )
        except Exception as e :
            print("Validation error:", e)
            continue
    
    if operations:
        result = await posts_collection.bulk_write(operations)


        logger.info(f"Sync Completed")
        logger.info(f"matched: {result.matched_count}")
        logger.info(f"modified: {result.modified_count}")
        logger.info(f"upserted: {len(result.upserted_ids)}")

        return {
            "matched": result.matched_count,
            "modified": result.modified_count,
            "upserted": len(result.upserted_ids)
        }
    return {"message": "No valid posts found"}



