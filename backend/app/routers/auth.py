from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import Credentials, UserOut
from app.security import create_token, password_hasher

router = APIRouter(prefix="/api/auth", tags=["auth"])


def find_user(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email.lower()))


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Credentials, db: Session = Depends(get_db)):
    if find_user(db, data.email):
        raise HTTPException(409, "Email is already registered")
    user = User(email=data.email.lower(),
                password_hash=password_hasher.hash(data.password))
    db.add(user)
    db.commit()
    return user


@router.post("/login")
def login(data: Credentials, db: Session = Depends(get_db)):
    user = find_user(db, data.email)
    if not user or not password_hasher.verify(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer",
            "role": user.role}