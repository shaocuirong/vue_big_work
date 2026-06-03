from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class BookmarkCreate(BaseModel):
    paper_id: int
    mastery_level: str = 'unread'


class BookmarkUpdate(BaseModel):
    mastery_level: Optional[str] = None
    progress: Optional[int] = Field(None, ge=0, le=100)


class BookmarkResponse(BaseModel):
    id: int
    paper_id: int
    user_id: int
    mastery_level: str
    progress: int
    created_at: datetime
    updated_at: datetime

    model_config = {'from_attributes': True}
