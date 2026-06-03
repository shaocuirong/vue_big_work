from sqlalchemy import func
from sqlalchemy.orm import Session, Query
from ..models import Paper


def _apply_filters(query: Query, discipline=None, year_from=None, year_to=None, importance_min=None) -> Query:
    if discipline:
        query = query.filter(Paper.discipline == discipline)
    if year_from:
        query = query.filter(Paper.year >= year_from)
    if year_to:
        query = query.filter(Paper.year <= year_to)
    if importance_min:
        query = query.filter(Paper.importance >= importance_min)
    return query


def get_discipline_stats(db: Session, discipline=None, year_from=None, year_to=None, importance_min=None):
    query = db.query(Paper.discipline, func.count(Paper.id))
    query = _apply_filters(query, discipline, year_from, year_to, importance_min)
    result = query.group_by(Paper.discipline).all()
    return [{'name': r[0], 'value': r[1]} for r in result]


def get_year_trends(db: Session, discipline=None, year_from=None, year_to=None, importance_min=None):
    query = db.query(Paper.year, func.count(Paper.id))
    query = _apply_filters(query, discipline, year_from, year_to, importance_min)
    result = query.group_by(Paper.year).order_by(Paper.year).all()
    return [{'year': r[0], 'count': r[1]} for r in result]


def get_keyword_stats(db: Session, discipline=None, year_from=None, year_to=None, importance_min=None):
    query = db.query(Paper.keywords)
    query = _apply_filters(query, discipline, year_from, year_to, importance_min)
    papers = query.all()
    word_count = {}
    for (kw,) in papers:
        if kw:
            for word in kw.split(','):
                word = word.strip()
                if word:
                    word_count[word] = word_count.get(word, 0) + 1
    result = sorted(
        [{'name': k, 'value': v} for k, v in word_count.items()],
        key=lambda x: x['value'], reverse=True
    )[:50]
    return result
