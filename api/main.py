from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncpg
import os
from api.routers import brands, visibility

async def get_db_pool():
    return await asyncpg.create_pool(os.environ.get("DATABASE_URL"))

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = await get_db_pool()
    yield
    await app.state.db.close()

app = FastAPI(
    title="AEO Tracker",
    description="Track brand visibility across AI models",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(brands.router)
app.include_router(visibility.router)

@app.get("/health")
async def health():
    return {"status": "ok"}