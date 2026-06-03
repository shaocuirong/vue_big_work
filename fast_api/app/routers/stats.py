from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import stats_service

router = APIRouter(prefix='/api/v1/stats', tags=['Stats'])


@router.get('/disciplines')
def get_discipline_stats(
    discipline: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None, ge=1990),
    year_to: Optional[int] = Query(None, ge=1990),
    importance_min: Optional[int] = Query(None, ge=1, le=5),
    db: Session = Depends(get_db),
):
    return stats_service.get_discipline_stats(db, discipline, year_from, year_to, importance_min)


@router.get('/year-trends')
def get_year_trends(
    discipline: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None, ge=1990),
    year_to: Optional[int] = Query(None, ge=1990),
    importance_min: Optional[int] = Query(None, ge=1, le=5),
    db: Session = Depends(get_db),
):
    return stats_service.get_year_trends(db, discipline, year_from, year_to, importance_min)


@router.get('/keywords')
def get_keywords(
    discipline: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None, ge=1990),
    year_to: Optional[int] = Query(None, ge=1990),
    importance_min: Optional[int] = Query(None, ge=1, le=5),
    db: Session = Depends(get_db),
):
    return stats_service.get_keyword_stats(db, discipline, year_from, year_to, importance_min)
