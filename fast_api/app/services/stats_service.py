from sqlalchemy import func
from sqlalchemy.orm import Session
from ..models import Paper


def get_discipline_stats(db: Session):
    result = db.query(
        Paper.discipline, func.count(Paper.id)
    ).group_by(Paper.discipline).all()
    return [{'name': r[0], 'value': r[1]} for r in result]


def get_year_trends(db: Session):
    result = db.query(
        Paper.year, func.count(Paper.id)
    ).group_by(Paper.year).order_by(Paper.year).all()
    return [{'year': r[0], 'count': r[1]} for r in result]


def get_keyword_stats(db: Session):
    papers = db.query(Paper.keywords).all()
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
