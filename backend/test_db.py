import asyncio
from app.db.session import engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, or_
from app.db.models import Doctor

async def test():
    async with AsyncSession(engine) as s:
        q = select(Doctor).where(or_(Doctor.specialty.ilike('%cardiology%'), Doctor.department.ilike('%cardiology%')))
        res = await s.execute(q)
        print(res.scalars().all())

asyncio.run(test())
