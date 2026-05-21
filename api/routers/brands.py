from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/brands", tags=["brands"])

class BrandCreate(BaseModel):
    name: str
    domain: str

@router.post("/")
async def create_brand(brand: BrandCreate, request: Request):
    db = request.app.state.db
    row = await db.fetchrow(
        "INSERT INTO brands (name, domain) VALUES ($1, $2) RETURNING *",
        brand.name, brand.domain
    )
    return dict(row)

@router.get("/")
async def list_brands(request: Request):
    db = request.app.state.db
    rows = await db.fetch("SELECT * FROM brands")
    return [dict(row) for row in rows]

@router.get("/{brand_id}")
async def get_brand(brand_id: int, request: Request):
    db = request.app.state.db
    row = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
    if not row:
        raise HTTPException(status_code=404, detail="Brand not found")
    return dict(row)

class CompetitorAdd(BaseModel):
    competitor_brand_id: int

@router.post("/{brand_id}/competitors")
async def add_competitor(brand_id: int, body: CompetitorAdd, request: Request):
    db = request.app.state.db
    
    brand = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    
    competitor = await db.fetchrow(
        "SELECT * FROM brands WHERE id = $1", 
        body.competitor_brand_id
    )
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor brand not found")

    if brand_id == body.competitor_brand_id:
        raise HTTPException(status_code=400, detail="A brand cannot be its own competitor")
    
    row = await db.fetchrow(
        """INSERT INTO competitors (brand_id, competitor_brand_id) 
        VALUES ($1, $2) RETURNING *""",
        brand_id, body.competitor_brand_id
    )
    return dict(row)

@router.get("/{brand_id}/competitors")
async def list_competitors(brand_id: int, request: Request):
    db = request.app.state.db
    rows = await db.fetch(
        """SELECT b.* FROM brands b
        JOIN competitors c ON c.competitor_brand_id = b.id
        WHERE c.brand_id = $1""",
        brand_id
    )
    return [dict(row) for row in rows]