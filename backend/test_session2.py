import asyncio
from app.db.session import engine
from sqlmodel import select, or_
from app.db.models import Doctor

async def check():
    async with engine.begin() as conn:
        q = select(Doctor).where(
            or_(
                Doctor.specialty.ilike('%cardiologist%'),
                Doctor.department.ilike('%cardiologist%')
            )
        )
        res = await conn.run_sync(lambda sync_conn: sync_conn.execute(q).fetchall())
        print(len(res))
        
asyncio.run(check())
