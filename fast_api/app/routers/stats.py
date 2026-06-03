from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import stats_service

router = APIRouter(prefix='/api/v1/stats', tags=['Stats'])


@router.get('/disciplines')
def get_discipline_stats(db: Session = Depends(get_db)):
    return stats_service.get_discipline_stats(db)


@router.get('/year-trends')
def get_year_trends(db: Session = Depends(get_db)):
    return stats_service.get_year_trends(db)


@router.get('/keywords')
def get_keywords(db: Session = Depends(get_db)):
    return stats_service.get_keyword_stats(db)
