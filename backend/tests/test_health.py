import pytest


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """T0.2: GET /health retorna 200 con status del sistema."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "version" in data
