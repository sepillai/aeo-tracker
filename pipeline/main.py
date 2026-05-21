import asyncpg
import asyncio
import os
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from pipeline.fetcher import fetch_and_store_response
from pipeline.analyzer import analyze_mention

async def run_pipeline(db: asyncpg.Pool):
    print("Pipeline starting...")
    
    queries = await db.fetch("SELECT * FROM queries")
    
    for query in queries:
        print(f"Processing query: {query['text']}")
        
        response = await fetch_and_store_response(
            db=db,
            query_id=query['id'],
            query_text=query['text'],
            model="claude-sonnet-4-6"
        )
        
        print(f"Got response from Claude, analyzing mentions...")
        
        brand_ids = await db.fetch(
            "SELECT brand_id FROM brand_queries WHERE query_id = $1",
            query['id']
        )
        
        for brand_record in brand_ids:
            brand = await db.fetchrow(
                "SELECT * FROM brands WHERE id = $1",
                brand_record['brand_id']
            )
            
            analysis = analyze_mention(
                brand_name=brand['name'],
                brand_domain=brand['domain'],
                response_text=response['raw_text']
            )
            
            await db.execute(
                """INSERT INTO mentions 
                (response_id, brand_id, mentioned, position, sentiment, context, visibility_score)
                VALUES ($1, $2, $3, $4, $5, $6, $7)""",
                response['id'],
                brand['id'],
                analysis['mentioned'],
                analysis['position'],
                analysis['sentiment'],
                analysis['context'],
                analysis['visibility_score']
            )
            
            print(f"  {brand['name']}: mentioned={analysis['mentioned']}, score={analysis['visibility_score']}")
    
    print("Pipeline complete.")

async def main():
    db = await asyncpg.create_pool(os.environ.get("DATABASE_URL"))
    
    await run_pipeline(db)
    
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_pipeline,
        trigger="interval",
        hours=24,
        args=[db],
        id="pipeline_job"
    )
    scheduler.start()
    print("Scheduler started. Pipeline will run every 24 hours.")
    
    try:
        while True:
            await asyncio.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())