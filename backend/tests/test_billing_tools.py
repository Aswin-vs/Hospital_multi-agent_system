import pytest
import json
from app.tools.billing_tools import get_invoice, record_payment

@pytest.mark.asyncio
async def test_record_negative_payment():
    # Test that negative payments are rejected
    result_str = await record_payment.ainvoke({"invoice_id": 1, "amount": -50.0, "method": "card"})
    result = json.loads(result_str)
    assert result["success"] is False
    assert "greater than zero" in result["reason"].lower()

@pytest.mark.asyncio
async def test_get_invoice_not_found():
    result_str = await get_invoice.ainvoke({"invoice_id": 99999})
    result = json.loads(result_str)
    assert result["success"] is False
    assert "not found" in result["reason"].lower()
