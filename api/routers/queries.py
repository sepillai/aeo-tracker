from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/queries", tags=["queries"])

class QueryCreate(BaseModel):
    text: str
    category: str
    brand_ids: list[int]

@router.post("/")
async def create_query(query: QueryCreate, request: Request):
    db = request.app.state.db

    for brand_id in query.brand_ids:
        brand = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
        if not brand:
            raise HTTPException(status_code=404, detail=f"Brand {brand_id} not found")

    row = await db.fetchrow(
        "INSERT INTO queries (text, category) VALUES ($1, $2) RETURNING *",
        query.text, query.category
    )
    query_id = row["id"]

    for brand_id in query.brand_ids:
        await db.execute(
            "INSERT INTO brand_queries (brand_id, query_id) VALUES ($1, $2)",
            brand_id, query_id
        )

    return {**dict(row), "brand_ids": query.brand_ids}

@router.get("/")
async def list_queries(request: Request):
    db = request.app.state.db
    rows = await db.fetch("SELECT * FROM queries")
    return [dict(row) for row in rows]

@router.get("/{query_id}")
async def get_query(query_id: int, request: Request):
    db = request.app.state.db
    row = await db.fetchrow("SELECT * FROM queries WHERE id = $1", query_id)
    if not row:
        raise HTTPException(status_code=404, detail="Query not found")

    brand_rows = await db.fetch(
        """SELECT b.* FROM brands b
        JOIN brand_queries bq ON bq.brand_id = b.id
        WHERE bq.query_id = $1""",
        query_id
    )
    return {**dict(row), "brands": [dict(b) for b in brand_rows]}