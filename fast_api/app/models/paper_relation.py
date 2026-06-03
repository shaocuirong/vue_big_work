from sqlalchemy import Column, Integer, Enum as SAEnum, ForeignKey
from ..database import Base

PAPER_RELATION_TYPES = ['citation', 'co_citation', 'shared_keywords', 'shared_authors']


class PaperRelation(Base):
    __tablename__ = 'paper_relations'

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    target_paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    relation_type = Column(SAEnum(*PAPER_RELATION_TYPES), nullable=False)
    strength = Column(Integer, nullable=False, default=1)
