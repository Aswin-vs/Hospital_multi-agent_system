import pytest
import json
from app.tools.appointment_tools import search_doctors, get_available_slots, book_appointment, reschedule_appointment, cancel_appointment

@pytest.mark.asyncio
async def test_search_doctors():
    result_str = await search_doctors.ainvoke({"specialty": "Cardiology"})
    result = json.loads(result_str)
    assert result["success"] is True
    assert isinstance(result["data"], list)

@pytest.mark.asyncio
async def test_get_available_slots():
    # Assuming doctor 1 exists
    result_str = await get_available_slots.ainvoke({"doctor_id": 1, "date_str": "2026-08-01"})
    result = json.loads(result_str)
    assert result["success"] is True
    assert isinstance(result["data"], list)

@pytest.mark.asyncio
async def test_book_and_cancel_appointment():
    # Book
    book_result_str = await book_appointment.ainvoke({"patient_id": 1, "doctor_id": 1, "slot_datetime": "2026-08-01T09:00:00"})
    book_result = json.loads(book_result_str)
    assert book_result["success"] is True
    
    appt_id = book_result["data"]["appointment_id"]
    
    # Double book (should fail)
    fail_result_str = await book_appointment.ainvoke({"patient_id": 2, "doctor_id": 1, "slot_datetime": "2026-08-01T09:00:00"})
    fail_result = json.loads(fail_result_str)
    assert fail_result["success"] is False
    assert "already booked" in fail_result["reason"].lower()
    
    # Cancel
    cancel_result_str = await cancel_appointment.ainvoke({"appointment_id": appt_id})
    cancel_result = json.loads(cancel_result_str)
    assert cancel_result["success"] is True
