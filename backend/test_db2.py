import asyncio
from app.db.session import engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, or_
from app.db.models import Doctor

async def test():
    async with AsyncSession(engine) as s:
        search_term = "cardiologist"
        q = select(Doctor).where(or_(Doctor.specialty.ilike(f"%{search_term}%"), Doctor.department.ilike(f"%{search_term}%")))
        res = await s.execute(q)
        print(res.scalars().all())

asyncio.run(test())
