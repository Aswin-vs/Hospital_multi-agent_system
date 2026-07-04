import pytest
import json
from app.tools.pharmacy_tools import lookup_drug_info, request_refill

@pytest.mark.asyncio
async def test_lookup_drug_info_not_found():
    result_str = await lookup_drug_info.ainvoke({"medicine_name": "NonExistentDrug"})
    result = json.loads(result_str)
    assert result["success"] is False

@pytest.mark.asyncio
async def test_request_refill_invalid_medicine():
    result_str = await request_refill.ainvoke({"patient_id": 1, "medicine_id": 99999, "prescription_ref": "RX123"})
    result = json.loads(result_str)
    assert result["success"] is False
    assert "not found" in result["reason"].lower()
