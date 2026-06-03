from sqlalchemy.orm import Session
from ..models import Paper


def get_papers(db: Session, page: int = 1, page_size: int = 12,
               search: str = None, discipline: str = None,
               tag: str = None, sort_by: str = 'created_at',
               sort_order: str = 'desc'):
    query = db.query(Paper)

    if search:
        query = query.filter(
            Paper.title.contains(search) | Paper.abstract.contains(search)
        )
    if discipline:
        query = query.filter(Paper.discipline == discipline)
    if tag:
        query = query.filter(Paper.keywords.contains(tag))

    order_col = getattr(Paper, sort_by, Paper.created_at)
    if sort_order == 'desc':
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_paper(db: Session, paper_id: int):
    return db.query(Paper).filter(Paper.id == paper_id).first()


def create_paper(db: Session, data: dict):
    paper = Paper(**data)
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper


def update_paper(db: Session, paper_id: int, data: dict):
    paper = get_paper(db, paper_id)
    if not paper:
        return None
    for key, value in data.items():
        if value is not None:
            setattr(paper, key, value)
    db.commit()
    db.refresh(paper)
    return paper


def delete_paper(db: Session, paper_id: int):
    paper = get_paper(db, paper_id)
    if not paper:
        return None
    db.delete(paper)
    db.commit()
    return paper
