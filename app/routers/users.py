from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies import AdminUser, CurrentUser, DbSession
from app.models import User
from app.schemas import UserOut

router = APIRouter(prefix="/users", tags=["Utilisateurs"])


@router.get("/me", response_model=UserOut)
def read_me(current_user: CurrentUser) -> User:
    return current_user


@router.get("", response_model=list[UserOut])
def list_users(_: AdminUser, db: DbSession, skip: int = 0, limit: int = 100) -> list[User]:
    limit = min(max(limit, 1), 200)
    return list(db.scalars(select(User).order_by(User.id).offset(max(skip, 0)).limit(limit)))


@router.patch("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(user_id: int, admin: AdminUser, db: DbSession) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable")
    if user.id == admin.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Impossible de désactiver son propre compte")
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, admin: AdminUser, db: DbSession) -> None:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable")
    if user.id == admin.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Impossible de supprimer son propre compte")
    db.delete(user)
    db.commit()
