from sqlalchemy import Column, Integer, String, Text, Enum as SAEnum, DateTime, func
from ..database import Base

DISCIPLINES = [
    'Mathematics', 'Physics', 'Computer Science',
    'Biology', 'Chemistry', 'Humanities', 'Engineering'
]


class Paper(Base):
    __tablename__ = 'papers'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    authors = Column(String(1000), nullable=False)
    discipline = Column(SAEnum(*DISCIPLINES), nullable=False)
    abstract = Column(Text)
    keywords = Column(String(1000))
    year = Column(Integer, nullable=False)
    link = Column(String(2000))
    importance = Column(Integer, nullable=False, default=3)
    created_at = Column(DateTime, server_default=func.now())
