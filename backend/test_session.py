import asyncio
from app.db.session import engine
from sqlmodel import select
from app.db.models import Doctor

async def check():
    async with engine.begin() as conn:
        res = await conn.run_sync(lambda sync_conn: sync_conn.execute(select(Doctor)).fetchall())
        print("Doctors in DB via Uvicorn's session engine:")
        print(len(res))
        
asyncio.run(check())
