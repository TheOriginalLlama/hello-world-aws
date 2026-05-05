import pytest

pytestmark = pytest.mark.asyncio


async def test_hello(client):
    r = await client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "hello"}


async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


async def test_counter_increments(client):
    r0 = await client.get("/counter")
    start = r0.json()["value"]
    r1 = await client.post("/counter")
    assert r1.json()["value"] == start + 1
    r2 = await client.post("/counter")
    assert r2.json()["value"] == start + 2
