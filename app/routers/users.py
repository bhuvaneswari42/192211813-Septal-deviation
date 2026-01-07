from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models import User, UserRead, UserUpdate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("/me", response_model=UserRead)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserRead)
def update_user_me(*, session: Session = Depends(get_session), user_update: UserUpdate, current_user: User = Depends(get_current_user)):
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    if user_update.email is not None:
        current_user.email = user_update.email
    
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user

@router.delete("/me", status_code=204)
def delete_user(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    """
    Permanently delete the current user and all associated data
    """
    # Delete password reset tokens first (since they might not cascade depending on relationship setup)
    from app.models import PasswordResetToken
    statement = select(PasswordResetToken).where(PasswordResetToken.user_id == current_user.id)
    tokens = session.exec(statement).all()
    for token in tokens:
        session.delete(token)
    
    # Session delete for user will triggers cascades for Scans defined in models.py
    session.delete(current_user)
    session.commit()
    return None
