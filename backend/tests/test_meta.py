import pytest
from app.main import app
from httpx import ASGITransport, AsyncClient
from phases.p2_storage.database import get_db
from phases.p2_storage.models.restaurant import Base
from phases.p2_storage.models.schemas import RestaurantRecord
from phases.p2_storage.repository import RestaurantRepository
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def client_with_data():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_local = sessionmaker(bind=engine)

    def override_get_db():
        session = session_local()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    session = session_local()
    RestaurantRepository(session).replace_all(
        [
            RestaurantRecord(
                name="Test",
                location="Bangalore",
                locality="Koramangala",
                cuisines=["Italian"],
                rating=4.2,
                budget_tier="medium",
                cost_for_two=700,
            ),
        ]
    )
    session.close()

    transport = ASGITransport(app=app)
    client = AsyncClient(transport=transport, base_url="http://test")
    yield client
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_meta_locations(client_with_data) -> None:
    response = await client_with_data.get("/api/v1/meta/locations")
    assert response.status_code == 200
    assert "Koramangala" in response.json()["locations"]


@pytest.mark.asyncio
async def test_meta_cuisines(client_with_data) -> None:
    response = await client_with_data.get("/api/v1/meta/cuisines")
    assert response.status_code == 200
    assert "Italian" in response.json()["cuisines"]
