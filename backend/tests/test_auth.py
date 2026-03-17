import uuid
from datetime import timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import create_access_token, decode_access_token
from app.main import app


class TestJWT:
    def test_create_token_has_required_claims(self):
        """T1.1: JWT generado contiene sub, email, user, roles, exp"""
        token = create_access_token({
            "sub": str(uuid.uuid4()),
            "email": "juan.montiel@godata.com.ec",
            "name": "Juan Carlos",
            "user": "jcmontie",
            "roles": ["ADMIN"],
        })
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        assert "sub" in payload
        assert "email" in payload
        assert "user" in payload
        assert "roles" in payload
        assert "exp" in payload

    def test_expired_token_raises_jwt_error(self):
        """T1.2: Token expirado lanza JWTError"""
        token = create_access_token(
            {"sub": str(uuid.uuid4()), "roles": ["VIEW_USER"]},
            expires_delta=timedelta(seconds=-1),
        )
        with pytest.raises(JWTError):
            decode_access_token(token)


@pytest.mark.asyncio
class TestAuthEndpoints:
    async def test_me_without_token_returns_401(self, client: AsyncClient):
        """T1.7: GET /auth/me sin token retorna 401"""
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_me_with_valid_token_returns_profile(self, authenticated_client: AsyncClient):
        """T1.8: GET /auth/me con token válido retorna perfil"""
        response = await authenticated_client.get("/api/v1/auth/me")
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "name" in data
        assert "role" in data
