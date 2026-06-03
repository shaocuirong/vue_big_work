from sqlalchemy import Column, Integer, DateTime, Enum as SAEnum, ForeignKey, func, UniqueConstraint, CheckConstraint
from ..database import Base

MASTERY_LEVELS = ['unread', 'reading', 'understanding', 'mastered', 'applied']


class Bookmark(Base):
    __tablename__ = 'bookmarks'
    __table_args__ = (
        UniqueConstraint('paper_id', 'user_id', name='uq_bookmark_paper_user'),
        CheckConstraint('progress >= 0 AND progress <= 100', name='ck_bookmark_progress_range'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mastery_level = Column(SAEnum(*MASTERY_LEVELS), nullable=False, default='unread')
    progress = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
