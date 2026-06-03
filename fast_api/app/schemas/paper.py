from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class PaperCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    authors: str = Field(..., min_length=1, max_length=1000)
    discipline: str
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    year: int
    link: Optional[str] = None
    importance: int = Field(default=3, ge=1, le=5)


class PaperUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    authors: Optional[str] = Field(None, min_length=1, max_length=1000)
    discipline: Optional[str] = None
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    year: Optional[int] = None
    link: Optional[str] = None
    importance: Optional[int] = Field(None, ge=1, le=5)


class PaperResponse(BaseModel):
    id: int
    title: str
    authors: str
    discipline: str
    abstract: Optional[str]
    keywords: Optional[str]
    year: int
    link: Optional[str]
    importance: int
    created_at: datetime

    model_config = {'from_attributes': True}


class PaperListResponse(BaseModel):
    items: list[PaperResponse]
    total: int
    page: int
    page_size: int
