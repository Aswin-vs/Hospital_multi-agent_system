from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    patient_id: Optional[int] = None
    message: str

class ChatResponse(BaseModel):
    reply: str
    active_agent: str
