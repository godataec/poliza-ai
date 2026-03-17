import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestUsers:
    async def test_list_users_as_admin_returns_200(self, authenticated_client: AsyncClient):
        """T1.9: GET /users con rol ADMIN retorna 200"""
        response = await authenticated_client.get("/api/v1/users")
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "total" in data

    async def test_list_users_as_view_user_returns_403(self, view_user_client: AsyncClient):
        """T1.10: GET /users con rol VIEW_USER retorna 403"""
        response = await view_user_client.get("/api/v1/users")
        assert response.status_code == 403
