from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..auth import require_user
from ..models import Paper, Bookmark, ReadingNote, User
from ..schemas.bookmark import BookmarkCreate, BookmarkUpdate, BookmarkResponse
from ..schemas.note import NoteCreate, NoteUpdate, NoteResponse
from ..schemas.paper import PaperResponse

router = APIRouter(prefix='/api/v1/personal', tags=['Personal'])


@router.get('/papers', response_model=list[PaperResponse])
def my_papers(
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return db.query(Paper).order_by(Paper.created_at.desc()).all()


@router.get('/bookmarks', response_model=list[BookmarkResponse])
def get_bookmarks(
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Bookmark)
        .filter(Bookmark.user_id == user.id)
        .order_by(Bookmark.created_at.desc())
        .all()
    )


@router.post('/bookmarks', response_model=BookmarkResponse, status_code=201)
def add_bookmark(
    data: BookmarkCreate,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    existing = db.query(Bookmark).filter(
        Bookmark.paper_id == data.paper_id,
        Bookmark.user_id == user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail='Already bookmarked')
    bookmark = Bookmark(
        paper_id=data.paper_id,
        user_id=user.id,
        mastery_level=data.mastery_level,
    )
    db.add(bookmark)
    db.commit()
    db.refresh(bookmark)
    return bookmark


@router.put('/bookmarks/{bookmark_id}', response_model=BookmarkResponse)
def update_bookmark(
    bookmark_id: int,
    data: BookmarkUpdate,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    bookmark = db.query(Bookmark).filter(
        Bookmark.id == bookmark_id,
        Bookmark.user_id == user.id,
    ).first()
    if not bookmark:
        raise HTTPException(status_code=404, detail='Bookmark not found')
    if data.mastery_level is not None:
        bookmark.mastery_level = data.mastery_level
    if data.progress is not None:
        bookmark.progress = data.progress
    db.commit()
    db.refresh(bookmark)
    return bookmark


@router.delete('/bookmarks/{bookmark_id}')
def remove_bookmark(
    bookmark_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    bookmark = db.query(Bookmark).filter(
        Bookmark.id == bookmark_id,
        Bookmark.user_id == user.id,
    ).first()
    if not bookmark:
        raise HTTPException(status_code=404, detail='Bookmark not found')
    db.delete(bookmark)
    db.commit()
    return {'message': 'Bookmark removed'}


@router.get('/bookmarks/papers', response_model=list[PaperResponse])
def get_bookmarked_papers(
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == user.id).all()
    paper_ids = [b.paper_id for b in bookmarks]
    if not paper_ids:
        return []
    return db.query(Paper).filter(Paper.id.in_(paper_ids)).all()


@router.get('/notes', response_model=list[NoteResponse])
def get_notes(
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ReadingNote)
        .filter(ReadingNote.user_id == user.id)
        .order_by(ReadingNote.updated_at.desc())
        .all()
    )


@router.post('/notes', response_model=NoteResponse, status_code=201)
def create_note(
    data: NoteCreate,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    note = ReadingNote(
        paper_id=data.paper_id,
        user_id=user.id,
        content=data.content,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.put('/notes/{note_id}', response_model=NoteResponse)
def update_note(
    note_id: int,
    data: NoteUpdate,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    note = db.query(ReadingNote).filter(
        ReadingNote.id == note_id,
        ReadingNote.user_id == user.id,
    ).first()
    if not note:
        raise HTTPException(status_code=404, detail='Note not found')
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


@router.delete('/notes/{note_id}')
def delete_note(
    note_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    note = db.query(ReadingNote).filter(
        ReadingNote.id == note_id,
        ReadingNote.user_id == user.id,
    ).first()
    if not note:
        raise HTTPException(status_code=404, detail='Note not found')
    db.delete(note)
    db.commit()
    return {'message': 'Note deleted'}
