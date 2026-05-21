from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/brands", tags=["visibility"])

@router.get("/{brand_id}/visibility")
async def get_visibility(brand_id: int, request: Request):
    db = request.app.state.db

    brand = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    mentions = await db.fetch(
        """SELECT 
            m.mentioned,
            m.position,
            m.sentiment,
            m.context,
            m.visibility_score,
            m.created_at,
            r.model,
            q.text as query_text,
            q.category
        FROM mentions m
        JOIN responses r ON r.id = m.response_id
        JOIN queries q ON q.id = r.query_id
        WHERE m.brand_id = $1
        ORDER BY m.created_at DESC""",
        brand_id
    )

    if not mentions:
        raise HTTPException(status_code=404, detail="No visibility data found for this brand")

    total = len(mentions)
    mentioned_count = sum(1 for m in mentions if m['mentioned'])
    avg_score = sum(m['visibility_score'] for m in mentions if m['visibility_score']) / mentioned_count if mentioned_count else 0

    sentiment_breakdown = {"positive": 0, "neutral": 0, "negative": 0}
    for m in mentions:
        if m['sentiment']:
            sentiment_breakdown[m['sentiment']] += 1

    return {
        "brand": dict(brand),
        "summary": {
            "total_queries": total,
            "mention_rate": round(mentioned_count / total * 100, 1),
            "average_visibility_score": round(avg_score, 2),
            "sentiment_breakdown": sentiment_breakdown
        },
        "mentions": [dict(m) for m in mentions]
    }

@router.get("/{brand_id}/competitors/visibility")
async def compare_competitor_visibility(brand_id: int, request: Request):
    db = request.app.state.db

    brand = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    competitor_brands = await db.fetch(
        """SELECT b.* FROM brands b
        JOIN competitors c ON c.competitor_brand_id = b.id
        WHERE c.brand_id = $1""",
        brand_id
    )

    if not competitor_brands:
        raise HTTPException(status_code=404, detail="No competitors found for this brand")

    async def get_brand_summary(b_id: int, b_name: str):
        mentions = await db.fetch(
            """SELECT m.mentioned, m.visibility_score, m.sentiment
            FROM mentions m
            WHERE m.brand_id = $1""",
            b_id
        )
        total = len(mentions)
        if total == 0:
            return {
                "brand_id": b_id,
                "brand_name": b_name,
                "total_queries": 0,
                "mention_rate": 0,
                "average_visibility_score": 0,
                "sentiment_breakdown": {"positive": 0, "neutral": 0, "negative": 0}
            }

        mentioned_count = sum(1 for m in mentions if m['mentioned'])
        avg_score = sum(m['visibility_score'] for m in mentions if m['visibility_score']) / mentioned_count if mentioned_count else 0
        sentiment_breakdown = {"positive": 0, "neutral": 0, "negative": 0}
        for m in mentions:
            if m['sentiment']:
                sentiment_breakdown[m['sentiment']] += 1

        return {
            "brand_id": b_id,
            "brand_name": b_name,
            "total_queries": total,
            "mention_rate": round(mentioned_count / total * 100, 1),
            "average_visibility_score": round(avg_score, 2),
            "sentiment_breakdown": sentiment_breakdown
        }

    primary_summary = await get_brand_summary(brand['id'], brand['name'])
    competitor_summaries = []
    for competitor in competitor_brands:
        summary = await get_brand_summary(competitor['id'], competitor['name'])
        competitor_summaries.append(summary)

    return {
        "primary_brand": primary_summary,
        "competitors": competitor_summaries
    }

@router.get("/{brand_id}/visibility/trend")
async def get_visibility_trend(brand_id: int, request: Request):
    db = request.app.state.db

    brand = await db.fetchrow("SELECT * FROM brands WHERE id = $1", brand_id)
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    rows = await db.fetch(
        """SELECT
            m.visibility_score,
            m.mentioned,
            m.sentiment,
            m.created_at,
            q.text as query_text,
            q.category,
            r.model
        FROM mentions m
        JOIN responses r ON r.id = m.response_id
        JOIN queries q ON q.id = r.query_id
        WHERE m.brand_id = $1
        ORDER BY m.created_at ASC""",
        brand_id
    )

    if not rows:
        raise HTTPException(status_code=404, detail="No trend data found for this brand")

    runs = {}
    for row in rows:
        date_key = row['created_at'].strftime("%Y-%m-%d %H:%M")
        if date_key not in runs:
            runs[date_key] = {
                "timestamp": date_key,
                "scores": [],
                "sentiments": [],
                "queries_tracked": 0
            }
        if row['visibility_score']:
            runs[date_key]['scores'].append(row['visibility_score'])
        if row['sentiment']:
            runs[date_key]['sentiments'].append(row['sentiment'])
        runs[date_key]['queries_tracked'] += 1

    trend = []
    for timestamp, data in runs.items():
        avg = round(sum(data['scores']) / len(data['scores']), 2) if data['scores'] else 0
        dominant_sentiment = max(
            set(data['sentiments']),
            key=data['sentiments'].count
        ) if data['sentiments'] else "neutral"

        trend.append({
            "timestamp": timestamp,
            "average_visibility_score": avg,
            "dominant_sentiment": dominant_sentiment,
            "queries_tracked": data['queries_tracked']
        })

    scores = [t['average_visibility_score'] for t in trend]
    delta = round(scores[-1] - scores[0], 2) if len(scores) > 1 else 0

    return {
        "brand": dict(brand),
        "trend": trend,
        "summary": {
            "total_pipeline_runs": len(trend),
            "starting_score": scores[0] if scores else 0,
            "latest_score": scores[-1] if scores else 0,
            "delta": delta,
            "direction": "up" if delta > 0 else "down" if delta < 0 else "flat"
        }
    }