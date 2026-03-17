from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.enums import UserRole
from app.schemas.user import UserListResponse, UserResponse
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])

_ALLOWED_ROLES = (
    UserRole.SUPER_ADMIN.value,
    UserRole.ADMIN.value,
    UserRole.REGISTER_USER.value,
)


@router.get("", response_model=UserListResponse)
async def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _=require_roles(*_ALLOWED_ROLES),
    db: AsyncSession = Depends(get_db),
):
    """Lista paginada de usuarios. Requiere rol SUPER_ADMIN, ADMIN o REGISTER_USER."""
    users, total = await user_service.get_all(db, page, page_size)
    return UserListResponse(
        users=[
            UserResponse(
                id=str(u.id),
                open_user_id=u.open_user_id,
                email=u.email,
                name=u.name,
                last_name=u.last_name,
                role=u.role,
                is_active=u.is_active,
                created_at=u.created_at,
            )
            for u in users
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{open_user_id}", response_model=UserResponse)
async def get_user(
    open_user_id: str,
    _=require_roles(*_ALLOWED_ROLES),
    db: AsyncSession = Depends(get_db),
):
    """Detalle de un usuario por open_user_id."""
    user = await user_service.get_by_open_user_id(db, open_user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse(
        id=str(user.id),
        open_user_id=user.open_user_id,
        email=user.email,
        name=user.name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
    )
