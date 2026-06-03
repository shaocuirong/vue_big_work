from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ConceptNode, ConceptRelation, DISCIPLINES
from ..schemas.knowledge import GraphResponse, GraphNode, GraphLink

router = APIRouter(prefix='/api/v1/knowledge', tags=['Knowledge'])


@router.get('/disciplines')
def get_disciplines():
    return [{'value': d, 'label': d} for d in DISCIPLINES]


@router.get('/{discipline}', response_model=GraphResponse)
def get_graph(discipline: str, db: Session = Depends(get_db)):
    if discipline not in DISCIPLINES:
        raise HTTPException(status_code=404, detail='Discipline not found')

    nodes = db.query(ConceptNode).filter(
        ConceptNode.discipline == discipline
    ).all()

    node_ids = [n.id for n in nodes]
    links = db.query(ConceptRelation).filter(
        ConceptRelation.source_id.in_(node_ids)
    ).all()

    graph_nodes = [
        GraphNode(
            id=n.id, name=n.name, discipline=n.discipline,
            description=n.description, importance=n.importance,
            symbolSize=15 + n.importance * 5
        )
        for n in nodes
    ]

    graph_links = [
        GraphLink(source=l.source_id, target=l.target_id, relation_type=l.relation_type)
        for l in links
    ]

    return GraphResponse(nodes=graph_nodes, links=graph_links)
