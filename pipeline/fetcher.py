import anthropic
import asyncpg
import os

async def fetch_and_store_response(db: asyncpg.Pool, query_id: int, query_text: str, model: str) -> dict:
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    
    message = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": query_text
            }
        ]
    )
    
    raw_text = message.content[0].text
    
    row = await db.fetchrow(
        """INSERT INTO responses (query_id, model, raw_text)
        VALUES ($1, $2, $3) RETURNING *""",
        query_id, model, raw_text
    )
    
    return dict(row)