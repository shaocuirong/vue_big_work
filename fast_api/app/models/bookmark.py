from sqlalchemy import Column, Integer, DateTime, Enum as SAEnum, ForeignKey, func
from ..database import Base

MASTERY_LEVELS = ['unread', 'reading', 'understanding', 'mastered', 'applied']


class Bookmark(Base):
    __tablename__ = 'bookmarks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mastery_level = Column(SAEnum(*MASTERY_LEVELS), nullable=False, default='unread')
    progress = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
