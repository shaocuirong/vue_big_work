from sqlalchemy import Column, Integer, String, Text, Enum as SAEnum, ForeignKey
from ..database import Base
from .paper import DISCIPLINES


class ConceptNode(Base):
    __tablename__ = 'concept_nodes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    discipline = Column(SAEnum(*DISCIPLINES), nullable=False)
    description = Column(Text)
    importance = Column(Integer, nullable=False, default=3)


class ConceptRelation(Base):
    __tablename__ = 'concept_relations'

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey('concept_nodes.id', ondelete='CASCADE'), nullable=False)
    target_id = Column(Integer, ForeignKey('concept_nodes.id', ondelete='CASCADE'), nullable=False)
    relation_type = Column(String(100))
