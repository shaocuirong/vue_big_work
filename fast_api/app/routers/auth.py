from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas.auth import RegisterRequest, LoginRequest, AuthResponse
from ..auth import hash_password, verify_password, create_token

router = APIRouter(prefix='/api/v1/auth', tags=['auth'])


@router.post('/register', response_model=AuthResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        (User.email == req.email) | (User.username == req.username)
    ).first()
    if existing:
        detail = 'Email already registered' if existing.email == req.email else 'Username already taken'
        raise HTTPException(status_code=400, detail=detail)

    user = User(
        username=req.username,
        email=req.email,
        password_hash=hash_password(req.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_token(user.id)
    return AuthResponse(
        token=token,
        user={'id': user.id, 'username': user.username, 'email': user.email},
    )


@router.post('/login', response_model=AuthResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid email or password')

    token = create_token(user.id)
    return AuthResponse(
        token=token,
        user={'id': user.id, 'username': user.username, 'email': user.email},
    )
