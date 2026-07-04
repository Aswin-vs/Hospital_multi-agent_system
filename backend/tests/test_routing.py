import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

@pytest.mark.asyncio
async def test_chat_appointment_routing():
    # A simple test to verify chat endpoint returns 200 and uses the Agent
    # We will mock the LLM call or just rely on a simple query
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/v1/chat", json={
            "patient_id": 1,
            "message": "Hi, who are you?"
        })
    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert data["active_agent"] == "AppointmentAgent"
