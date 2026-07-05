import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool
from sqlmodel import select
from app.db.session import engine
from app.db.models import Doctor, Appointment, Patient, AuditLog
from sqlalchemy.ext.asyncio import AsyncSession

async def log_audit(session: AsyncSession, actor: str, action: str, payload: dict):
    audit = AuditLog(actor=actor, action=action, payload=payload)
    session.add(audit)
    await session.commit()

@tool
async def search_doctors(specialty: str = None) -> str:
    """Search for doctors, optionally by specialty."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            query = select(Doctor)
            if specialty:
                search_term = specialty.lower().strip()
                if search_term.endswith('s') and not search_term.endswith('ss'):
                    search_term = search_term[:-1]
                from sqlmodel import or_
                query = query.where(
                    or_(
                        Doctor.specialty.ilike(f"%{search_term}%"),
                        Doctor.department.ilike(f"%{search_term}%")
                    )
                )
            result = await session.execute(query)
            doctors = result.scalars().all()
            
            doctors_data = [
                {
                    "id": d.id,
                    "name": d.name,
                    "specialty": d.specialty,
                    "department": d.department,
                    "fee": d.consultation_fee
                }
                for d in doctors
            ]
            
            print(f"DEBUG: search_doctors({specialty=}) returning {len(doctors_data)} doctors")
            
            res_str = json.dumps({"success": True, "data": doctors_data})
            
            await log_audit(session, actor="AppointmentAgent", action="search_doctors", payload={"specialty": specialty})
            
            if not doctors:
                return json.dumps({"success": True, "data": [], "reason": "No doctors found."})
                
            return res_str
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def get_available_slots(doctor_id: int, date_str: str) -> str:
    """Get available appointment slots for a doctor on a specific date (YYYY-MM-DD)."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            query = select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.status == "booked"
            )
            result = await session.execute(query)
            booked = result.scalars().all()
            
            # Simple mock logic for availability
            slots = [f"{date_str}T09:00:00", f"{date_str}T10:00:00", f"{date_str}T11:00:00", f"{date_str}T14:00:00", f"{date_str}T15:00:00"]
            booked_slots = [app.slot_datetime.isoformat() for app in booked if app.slot_datetime.strftime("%Y-%m-%d") == date_str]
            available = [s for s in slots if s not in booked_slots]
            
            await log_audit(session, "AppointmentAgent", "get_available_slots", {"doctor_id": doctor_id, "date": date_str})
            return json.dumps({"success": True, "data": available})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def book_appointment(patient_id: int, doctor_id: int, slot_datetime: str) -> str:
    """Book an appointment for a patient with a doctor at a specific datetime (ISO format)."""
    try:
        dt = datetime.fromisoformat(slot_datetime)
        async with AsyncSession(engine, expire_on_commit=False) as session:
            # Check for double booking
            query = select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.slot_datetime == dt,
                Appointment.status == "booked"
            )
            result = await session.execute(query)
            if result.scalars().first():
                return json.dumps({"success": False, "reason": "Slot already booked. Please choose another slot."})
                
            appt = Appointment(patient_id=patient_id, doctor_id=doctor_id, slot_datetime=dt)
            session.add(appt)
            await session.commit()
            
            await log_audit(session, "AppointmentAgent", "book_appointment", {"patient_id": patient_id, "doctor_id": doctor_id, "slot": slot_datetime, "appointment_id": appt.id})
            return json.dumps({"success": True, "data": {"appointment_id": appt.id}, "reason": "Appointment booked successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def reschedule_appointment(appointment_id: int, new_slot_datetime: str) -> str:
    """Reschedule an existing appointment to a new datetime (ISO format)."""
    try:
        dt = datetime.fromisoformat(new_slot_datetime)
        async with AsyncSession(engine, expire_on_commit=False) as session:
            appt = await session.get(Appointment, appointment_id)
            if not appt:
                return json.dumps({"success": False, "reason": "Appointment not found."})
                
            # Check double booking
            query = select(Appointment).where(
                Appointment.doctor_id == appt.doctor_id,
                Appointment.slot_datetime == dt,
                Appointment.status == "booked"
            )
            result = await session.execute(query)
            if result.scalars().first():
                return json.dumps({"success": False, "reason": "New slot already booked by another patient."})
                
            appt.slot_datetime = dt
            await session.commit()
            
            await log_audit(session, "AppointmentAgent", "reschedule_appointment", {"appointment_id": appointment_id, "new_slot": new_slot_datetime})
            return json.dumps({"success": True, "reason": "Appointment rescheduled successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def cancel_appointment(appointment_id: int) -> str:
    """Cancel an existing appointment."""
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            appt = await session.get(Appointment, appointment_id)
            if not appt:
                return json.dumps({"success": False, "reason": "Appointment not found."})
                
            appt.status = "cancelled"
            await session.commit()
            
            await log_audit(session, "AppointmentAgent", "cancel_appointment", {"appointment_id": appointment_id})
            return json.dumps({"success": True, "reason": "Appointment cancelled successfully."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def predict_no_show_risk(patient_id: int, slot_datetime: str) -> str:
    """Predict the risk of a patient not showing up (Returns a float 0.0-1.0). Requires patient ID and proposed slot datetime (ISO format)."""
    try:
        from app.ml.predict import predict_no_show
        from datetime import date
        
        dt = datetime.fromisoformat(slot_datetime)
        async with AsyncSession(engine, expire_on_commit=False) as session:
            patient = await session.get(Patient, patient_id)
            if not patient:
                return json.dumps({"success": False, "reason": "Patient not found."})
                
            age = (date.today() - patient.dob).days // 365
            scheduling_gap_days = (dt.date() - date.today()).days
            
            query = select(Appointment).where(Appointment.patient_id == patient_id, Appointment.status == "no_show")
            result = await session.execute(query)
            prior_no_shows = len(result.scalars().all())
            
            is_weekend = 1 if dt.weekday() >= 5 else 0
            
            features = {
                "age": age,
                "scheduling_gap_days": max(0, scheduling_gap_days),
                "prior_no_shows": prior_no_shows,
                "sms_reminder_sent": 0,
                "is_weekend": is_weekend
            }
            
            risk_score = predict_no_show(features)
            
            await log_audit(session, "AppointmentAgent", "predict_no_show_risk", {"patient_id": patient_id, "features": features, "risk": risk_score})
            return json.dumps({"success": True, "data": {"risk_score": risk_score}, "reason": "Risk score calculated."})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

@tool
async def send_reminder(appointment_id: int) -> str:
    """Send an SMS/WhatsApp reminder for an appointment."""
    return json.dumps({"success": True, "reason": "Reminder sent successfully (mocked)."})

APPOINTMENT_TOOLS = [
    search_doctors, get_available_slots, book_appointment, 
    reschedule_appointment, cancel_appointment, 
    predict_no_show_risk, send_reminder
]
