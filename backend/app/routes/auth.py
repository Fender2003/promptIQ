"""
Authentication routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database import get_db
from app.models.user import User
from app.services import AuthService
from app.schemas import UserRegister, UserLogin, UserResponse, TokenResponse

router = APIRouter()
auth_service = AuthService()


@router.post("/register", response_model=TokenResponse)
def register(user: UserRegister, db: Session = Depends(get_db)):
    """Register a new user."""
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    new_user = auth_service.create_user(db, user.email, user.name, user.password)

    access_token = auth_service.create_access_token(
        data={"sub": str(new_user.id)},
        expires_delta=timedelta(hours=24),
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.from_orm(new_user),
    )


@router.post("/login", response_model=TokenResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    """Login a user."""
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    access_token = auth_service.create_access_token(
        data={"sub": str(db_user.id)},
        expires_delta=timedelta(hours=24),
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.from_orm(db_user),
    )


@router.get("/me", response_model=UserResponse)
def get_current_user(
    authorization: str = Header(None), db: Session = Depends(get_db)
):
    """Get current authenticated user."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )

    token = authorization.replace("Bearer ", "")
    user = auth_service.get_current_user(token, db)
    return UserResponse.from_orm(user)
