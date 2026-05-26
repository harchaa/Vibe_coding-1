import pytest
from app.main import app
from httpx import ASGITransport, AsyncClient


@pytest.mark.asyncio
async def test_health_returns_ok() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["phase"] == 5
    assert body["user_input_channel"] == "web_ui"
    assert body["checks"]["api"] == "up"


@pytest.mark.asyncio
async def test_root_returns_200() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")

    assert response.status_code == 200
    # When frontend dist/ is built, root returns the SPA index.html (HTML, not JSON).
    # When no dist, root returns a JSON stub with a docs link.
    ct = response.headers.get("content-type", "")
    if "application/json" in ct:
        assert "docs" in response.json()
