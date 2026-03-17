import uuid
from datetime import datetime

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.security import create_access_token, get_current_user
from app.main import app
from app.models.user import User


def _make_user(role: str) -> User:
    user = User.__new__(User)
    user.id = str(uuid.uuid4())
    user.open_user_id = "test-oid"
    user.email = "juan.montiel@godata.com.ec"
    user.name = "Juan Carlos"
    user.last_name = "Montiel"
    user.role = role
    user.is_active = True
    user.is_deleted = False
    user.created_at = datetime.utcnow()
    user.updated_at = None
    user.created_by = None
    user.updated_by = None
    return user


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def authenticated_client():
    """AsyncClient autenticado con rol ADMIN."""
    fake_user = _make_user("ADMIN")
    app.dependency_overrides[get_current_user] = lambda: fake_user
    token = create_access_token({
        "sub": str(fake_user.id),
        "email": fake_user.email,
        "name": fake_user.name,
        "user": fake_user.open_user_id,
        "roles": [fake_user.role],
    })
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
        headers={"Authorization": f"Bearer {token}"},
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def view_user_client():
    """AsyncClient autenticado con rol VIEW_USER (acceso restringido)."""
    fake_user = _make_user("VIEW_USER")
    app.dependency_overrides[get_current_user] = lambda: fake_user
    token = create_access_token({
        "sub": str(fake_user.id),
        "email": fake_user.email,
        "name": fake_user.name,
        "user": fake_user.open_user_id,
        "roles": [fake_user.role],
    })
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
        headers={"Authorization": f"Bearer {token}"},
    ) as ac:
        yield ac
    app.dependency_overrides.clear()
