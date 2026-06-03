from typing import Optional
from pydantic import BaseModel


class GraphNode(BaseModel):
    id: int
    name: str
    discipline: str
    description: Optional[str]
    importance: int
    symbolSize: int = 30

    model_config = {'from_attributes': True}


class GraphLink(BaseModel):
    source: int
    target: int
    relation_type: Optional[str]


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    links: list[GraphLink]
