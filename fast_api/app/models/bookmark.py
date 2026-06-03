from sqlalchemy import Column, Integer, DateTime, ForeignKey, func
from ..database import Base


class Bookmark(Base):
    __tablename__ = 'bookmarks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False, unique=True)
    created_at = Column(DateTime, server_default=func.now())
