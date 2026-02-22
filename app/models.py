from pydantic import BaseModel
from typing import Optional

class PostModel(BaseModel):
    user_id: int
    post_id: int
    title: str
    body: str