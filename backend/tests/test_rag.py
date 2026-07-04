import pytest
import json
from app.tools.rag_tools import lookup_hospital_policy

@pytest.mark.asyncio
async def test_lookup_hospital_policy_found():
    # Because we ingested visiting hours, it should find it
    result_str = await lookup_hospital_policy.ainvoke({"query": "What are the visiting hours for the ICU?"})
    result = json.loads(result_str)
    
    assert result["success"] is True
    assert "ICU" in result["data"]

@pytest.mark.asyncio
async def test_lookup_hospital_policy_not_found_escalate():
    # A completely unrelated query should hit the distance threshold and escalate
    result_str = await lookup_hospital_policy.ainvoke({"query": "What is the recipe for chocolate cake?"})
    result = json.loads(result_str)
    
    assert result["success"] is False
    assert "escalate" in result["reason"]
