from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.db import close_pool, connection, init_pool


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_pool()
    yield
    await close_pool()


app = FastAPI(title="hello-aws", lifespan=lifespan)


@app.get("/")
async def hello() -> dict[str, str]:
    return {"message": "hello"}


@app.get("/health")
async def health() -> dict[str, str]:
    try:
        async with connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT 1")
                await cur.fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"db unreachable: {exc}")
    return {"status": "ok"}


@app.post("/counter")
async def increment_counter() -> dict[str, int]:
    async with connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "UPDATE app_counter SET value = value + 1 WHERE id = 1 RETURNING value"
            )
            row = await cur.fetchone()
    return {"value": row[0]}


@app.get("/counter")
async def get_counter() -> dict[str, int]:
    async with connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute("SELECT value FROM app_counter WHERE id = 1")
            row = await cur.fetchone()
    return {"value": row[0]}
