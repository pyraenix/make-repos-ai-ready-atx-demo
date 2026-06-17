"""Order endpoint tests."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


async def test_create_order(client):
    payload = {"customer_id": "c1", "product": "Widget", "quantity": 2, "total": 59.98}
    r = await client.post("/api/orders/", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["product"] == "Widget"
    assert data["status"] == "pending"


async def test_get_order_not_found(client):
    r = await client.get("/api/orders/nonexistent")
    assert r.status_code == 404


async def test_list_orders(client):
    r = await client.get("/api/orders/")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
