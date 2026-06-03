from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Paper, PaperRelation
from ..schemas.paper import PaperResponse

router = APIRouter(prefix='/api/v1/graph', tags=['Graph'])


@router.get('/relations')
def get_graph_relations(
    discipline: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None, ge=1990),
    year_to: Optional[int] = Query(None, ge=1990),
    importance_min: Optional[int] = Query(None, ge=1, le=5),
    relation_types: Optional[str] = Query(None, description='Comma-separated relation types'),
    db: Session = Depends(get_db),
):
    # Build filtered paper query
    query = db.query(Paper)
    if discipline:
        query = query.filter(Paper.discipline == discipline)
    if year_from:
        query = query.filter(Paper.year >= year_from)
    if year_to:
        query = query.filter(Paper.year <= year_to)
    if importance_min:
        query = query.filter(Paper.importance >= importance_min)

    papers = query.all()
    paper_ids = {p.id for p in papers}

    # Build nodes
    nodes = []
    for p in papers:
        nodes.append({
            'id': p.id,
            'title': p.title,
            'discipline': p.discipline,
            'importance': p.importance,
            'year': p.year,
            'keywords': p.keywords.split(', ') if p.keywords else [],
        })

    # Build links: only relations where BOTH source AND target are in filtered set
    if not paper_ids:
        return {'nodes': [], 'links': []}

    rel_query = db.query(PaperRelation).filter(
        PaperRelation.source_paper_id.in_(paper_ids),
        PaperRelation.target_paper_id.in_(paper_ids),
    )
    if relation_types:
        types_list = [t.strip() for t in relation_types.split(',') if t.strip()]
        if types_list:
            rel_query = rel_query.filter(PaperRelation.relation_type.in_(types_list))

    relations = rel_query.all()
    links = []
    for r in relations:
        links.append({
            'source': r.source_paper_id,
            'target': r.target_paper_id,
            'type': r.relation_type,
            'strength': r.strength,
        })

    return {'nodes': nodes, 'links': links}
