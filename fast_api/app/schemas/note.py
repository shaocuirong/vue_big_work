from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    paper_id: int
    content: str = Field(..., min_length=1)


class NoteUpdate(BaseModel):
    content: str = Field(..., min_length=1)


class NoteResponse(BaseModel):
    id: int
    paper_id: int
    content: str
    created_at: datetime
    updated_at: datetime

    model_config = {'from_attributes': True}
