from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.paper import PaperCreate, PaperUpdate, PaperResponse, PaperListResponse
from ..services import paper_service

router = APIRouter(prefix='/api/v1/papers', tags=['Papers'])


@router.get('', response_model=PaperListResponse)
def list_papers(
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    search: str = Query(None),
    discipline: str = Query(None),
    tag: str = Query(None),
    sort_by: str = Query('created_at'),
    sort_order: str = Query('desc'),
    db: Session = Depends(get_db),
):
    items, total = paper_service.get_papers(
        db, page, page_size, search, discipline, tag, sort_by, sort_order
    )
    return {
        'items': items,
        'total': total,
        'page': page,
        'page_size': page_size,
    }


@router.get('/{paper_id}', response_model=PaperResponse)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = paper_service.get_paper(db, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail='Paper not found')
    return paper


@router.post('', response_model=PaperResponse, status_code=201)
def create_paper(data: PaperCreate, db: Session = Depends(get_db)):
    return paper_service.create_paper(db, data.model_dump())


@router.put('/{paper_id}', response_model=PaperResponse)
def update_paper(paper_id: int, data: PaperUpdate, db: Session = Depends(get_db)):
    paper = paper_service.update_paper(db, paper_id, data.model_dump(exclude_none=True))
    if not paper:
        raise HTTPException(status_code=404, detail='Paper not found')
    return paper


@router.delete('/{paper_id}')
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = paper_service.delete_paper(db, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail='Paper not found')
    return {'message': 'Paper deleted successfully'}
