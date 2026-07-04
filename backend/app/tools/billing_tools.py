import json
from typing import Optional
from langchain_core.tools import tool
from sqlmodel import select
from app.db.session import engine
from app.db.models import Invoice, Payment, InsuranceClaim
from app.tools.appointment_tools import log_audit
from sqlalchemy.ext.asyncio import AsyncSession

@tool
async def get_invoice(invoice_id: int) -> str:
    """Get the details and status of a specific invoice by ID."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            invoice = await session.get(Invoice, invoice_id)
            if not invoice:
                return json.dumps({"success": False, "reason": "Invoice not found."})
                
            await log_audit(session, "BillingAgent", "get_invoice", {"invoice_id": invoice_id})
            data = {
                "id": invoice.id,
                "amount": invoice.amount,
                "status": invoice.status,
                "patient_id": invoice.patient_id
            }
            return json.dumps({"success": True, "data": data})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def explain_charges(invoice_id: int) -> str:
    """Get a detailed breakdown of the charges (line items) for an invoice."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            invoice = await session.get(Invoice, invoice_id)
            if not invoice:
                return json.dumps({"success": False, "reason": "Invoice not found."})
                
            await log_audit(session, "BillingAgent", "explain_charges", {"invoice_id": invoice_id})
            # line_items is JSON
            return json.dumps({"success": True, "data": invoice.line_items})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def record_payment(invoice_id: int, amount: float, method: str) -> str:
    """Record a payment for an invoice. Simulates processing a payment."""
    if amount <= 0:
        return json.dumps({"success": False, "reason": "Payment amount must be greater than zero."})
        
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            invoice = await session.get(Invoice, invoice_id)
            if not invoice:
                return json.dumps({"success": False, "reason": "Invoice not found."})
                
            if invoice.status == "paid":
                return json.dumps({"success": False, "reason": "Invoice is already fully paid."})
                
            payment = Payment(invoice_id=invoice_id, amount=amount, method=method)
            session.add(payment)
            
            # Simplified logic: If any payment is made, mark as paid (for MVP).
            # In a real system, we'd check if sum(payments) >= invoice.amount
            invoice.status = "paid"
            
            await session.commit()
            await log_audit(session, "BillingAgent", "record_payment", {"invoice_id": invoice_id, "amount": amount, "method": method})
            
            return json.dumps({"success": True, "reason": "Payment recorded successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def check_insurance_status(patient_id: int) -> str:
    """Check the active insurance claim status for a patient."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            query = select(InsuranceClaim).where(InsuranceClaim.patient_id == patient_id)
            result = await session.execute(query)
            claim = result.scalars().first()
            
            await log_audit(session, "BillingAgent", "check_insurance_status", {"patient_id": patient_id})
            
            if not claim:
                return json.dumps({"success": True, "data": None, "reason": "No active insurance found."})
                
            data = {
                "insurer": claim.insurer,
                "policy_number": claim.policy_number,
                "status": claim.status,
                "coverage_pct": claim.coverage_pct
            }
            return json.dumps({"success": True, "data": data})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def request_refund(invoice_id: int) -> str:
    """Submit a refund request for a paid invoice."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            invoice = await session.get(Invoice, invoice_id)
            if not invoice:
                return json.dumps({"success": False, "reason": "Invoice not found."})
                
            if invoice.status != "paid":
                return json.dumps({"success": False, "reason": "Only paid invoices can be refunded."})
                
            invoice.status = "refunded"
            await session.commit()
            
            await log_audit(session, "BillingAgent", "request_refund", {"invoice_id": invoice_id})
            return json.dumps({"success": True, "reason": "Refund processed successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

BILLING_TOOLS = [get_invoice, explain_charges, record_payment, check_insurance_status, request_refund]
