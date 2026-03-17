import uuid
from typing import Optional, Tuple, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.services.encryption import encrypt, decrypt


async def verify_and_save(
    db: AsyncSession,
    open_user_id: str,
    email: str,
    name: str,
    last_name: Optional[str],
    role: str = "VIEW_USER",
) -> User:
    """Upsert user by open_user_id. PII fields are AES-256 encrypted before persisting."""
    result = await db.execute(
        select(User).where(User.open_user_id == open_user_id, User.is_deleted == False)
    )
    user = result.scalar_one_or_none()

    enc_email = encrypt(email)
    enc_name = encrypt(name)
    enc_last_name = encrypt(last_name) if last_name else None

    if user is None:
        user = User(
            id=str(uuid.uuid4()),
            open_user_id=open_user_id,
            email=enc_email,
            name=enc_name,
            last_name=enc_last_name,
            role=role,
        )
        db.add(user)
    else:
        user.email = enc_email
        user.name = enc_name
        user.last_name = enc_last_name

    await db.commit()
    await db.refresh(user)
    return user


async def get_all(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[User], int]:
    """Return paginated users (not soft-deleted), with decrypted PII."""
    base_q = select(User).where(User.is_deleted == False)
    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar_one()

    offset = (page - 1) * page_size
    rows = await db.execute(base_q.offset(offset).limit(page_size))
    users = list(rows.scalars().all())

    for u in users:
        u.email = _safe_decrypt(u.email)
        u.name = _safe_decrypt(u.name)
        if u.last_name:
            u.last_name = _safe_decrypt(u.last_name)

    return users, total


async def get_by_open_user_id(db: AsyncSession, open_user_id: str) -> Optional[User]:
    result = await db.execute(
        select(User).where(User.open_user_id == open_user_id, User.is_deleted == False)
    )
    user = result.scalar_one_or_none()
    if user:
        user.email = _safe_decrypt(user.email)
        user.name = _safe_decrypt(user.name)
        if user.last_name:
            user.last_name = _safe_decrypt(user.last_name)
    return user


async def deactivate(db: AsyncSession, open_user_id: str) -> Optional[User]:
    result = await db.execute(
        select(User).where(User.open_user_id == open_user_id, User.is_deleted == False)
    )
    user = result.scalar_one_or_none()
    if user:
        user.is_active = False
        await db.commit()
        await db.refresh(user)
    return user


def _safe_decrypt(value: str) -> str:
    try:
        return decrypt(value)
    except Exception:
        return value
