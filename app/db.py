import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from psycopg_pool import AsyncConnectionPool

SCHEMA = """
CREATE TABLE IF NOT EXISTS app_counter (
    id INTEGER PRIMARY KEY,
    value BIGINT NOT NULL DEFAULT 0,
    CHECK (id = 1)
);
INSERT INTO app_counter (id, value) VALUES (1, 0)
ON CONFLICT (id) DO NOTHING;
"""


def database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if url:
        return url
    user = os.environ["DB_USER"]
    password = os.environ["DB_PASSWORD"]
    host = os.environ["DB_HOST"]
    port = os.environ.get("DB_PORT", "5432")
    name = os.environ["DB_NAME"]
    return f"postgresql://{user}:{password}@{host}:{port}/{name}"


_pool: AsyncConnectionPool | None = None


async def init_pool() -> AsyncConnectionPool:
    global _pool
    if _pool is None:
        _pool = AsyncConnectionPool(database_url(), min_size=1, max_size=5, open=False)
        await _pool.open()
    async with _pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(SCHEMA)
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


@asynccontextmanager
async def connection() -> AsyncIterator:
    assert _pool is not None, "pool not initialized"
    async with _pool.connection() as conn:
        yield conn
