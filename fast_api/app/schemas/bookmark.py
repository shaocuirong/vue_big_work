from datetime import datetime
from pydantic import BaseModel


class BookmarkCreate(BaseModel):
    paper_id: int


class BookmarkResponse(BaseModel):
    id: int
    paper_id: int
    created_at: datetime

    model_config = {'from_attributes': True}
