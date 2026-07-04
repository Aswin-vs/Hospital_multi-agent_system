import json
from typing import Optional
from langchain_core.tools import tool
from sqlmodel import select
from app.db.session import engine
from app.db.models import Medicine, RefillRequest
from app.tools.appointment_tools import log_audit
from sqlalchemy.ext.asyncio import AsyncSession

@tool
async def check_stock(medicine_name: str) -> str:
    """Check the stock quantity and price of a medicine by name."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            query = select(Medicine).where(Medicine.name.ilike(f"%{medicine_name}%"))
            result = await session.execute(query)
            medicines = result.scalars().all()
            
            await log_audit(session, "PharmacyAgent", "check_stock", {"medicine_name": medicine_name})
            
            if not medicines:
                return json.dumps({"success": True, "data": [], "reason": "No medicines found matching that name."})
                
            data = [{"id": m.id, "name": m.name, "stock_qty": m.stock_qty, "unit_price": m.unit_price, "requires_rx": m.requires_rx} for m in medicines]
            return json.dumps({"success": True, "data": data})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def request_refill(patient_id: int, medicine_id: int, prescription_ref: str) -> str:
    """Request a refill for a prescription medicine. Decrements stock if approved."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            medicine = await session.get(Medicine, medicine_id)
            if not medicine:
                return json.dumps({"success": False, "reason": "Medicine not found."})
                
            if medicine.stock_qty <= 0:
                return json.dumps({"success": False, "reason": "Out of stock."})
                
            # Create request
            refill = RefillRequest(
                patient_id=patient_id, 
                medicine_id=medicine_id, 
                prescription_ref=prescription_ref,
                status="approved" # Auto-approve for MVP
            )
            session.add(refill)
            
            # Decrement stock
            medicine.stock_qty -= 1
            
            await session.commit()
            
            await log_audit(session, "PharmacyAgent", "request_refill", {"patient_id": patient_id, "medicine_id": medicine_id, "refill_id": refill.id})
            return json.dumps({"success": True, "data": {"refill_id": refill.id}, "reason": "Refill requested and approved successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def lookup_drug_info(medicine_name: str) -> str:
    """Look up generic name, category, and prescription requirements for a drug."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            query = select(Medicine).where(Medicine.name.ilike(f"%{medicine_name}%"))
            result = await session.execute(query)
            medicine = result.scalars().first()
            
            await log_audit(session, "PharmacyAgent", "lookup_drug_info", {"medicine_name": medicine_name})
            
            if not medicine:
                return json.dumps({"success": False, "reason": "Medicine not found."})
                
            data = {
                "name": medicine.name,
                "generic_name": medicine.generic_name,
                "category": medicine.category,
                "requires_rx": medicine.requires_rx
            }
            return json.dumps({"success": True, "data": data})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def get_refill_status(refill_id: int) -> str:
    """Check the status of an existing refill request."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            refill = await session.get(RefillRequest, refill_id)
            if not refill:
                return json.dumps({"success": False, "reason": "Refill request not found."})
                
            await log_audit(session, "PharmacyAgent", "get_refill_status", {"refill_id": refill_id})
            return json.dumps({"success": True, "data": {"status": refill.status}})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

PHARMACY_TOOLS = [check_stock, request_refill, lookup_drug_info, get_refill_status]
