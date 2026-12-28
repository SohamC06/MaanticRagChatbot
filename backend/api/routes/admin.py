
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pwdlib import PasswordHash
from uuid import UUID

from backend.database.connection import get_db
from backend.database.models import User
from backend.api.schemas.user import UserCreate, UserResponse


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)

password_hash = PasswordHash.recommended()


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    email = str(user_data.email).lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="A user with this email already exists"
        )

    hashed_password = password_hash.hash(user_data.password)

    new_user = User(
        email=email,
        password_hash=hashed_password,
        role=user_data.role
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A user with this email already exists"
        )

    return new_user


@router.get(
    "/users",
    response_model=list[UserResponse]
)
def get_users(db: Session = Depends(get_db)):

    users = db.query(User).order_by(
        User.created_at.desc()
    ).all()

    return users
