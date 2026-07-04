from langchain_core.tools import tool
from typing import Optional, Dict
from app.db.session import engine
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import EscalationTicket
import logging

logger = logging.getLogger(__name__)

@tool
async def escalate_to_human(reason: str, patient_id: Optional[int] = None, context: Optional[str] = None) -> str:
    """
    Creates an escalation ticket to transfer the user to a human staff member.
    Use this tool when:
    - The user explicitly asks to speak to a human or agent.
    - The user is experiencing a medical emergency (e.g. chest pain, bleeding).
    - The user is highly frustrated or angry.
    - The request is completely outside the hospital's automated capabilities.
    
    Args:
        reason: The reason for the escalation (e.g. "Medical Emergency", "User Frustrated", "Complex Request").
        patient_id: The ID of the patient (if known in context).
        context: Any extra context from the conversation that the human agent should know.
    """
    try:
        async with AsyncSession(engine) as db:
            ticket = EscalationTicket(
                patient_id=patient_id,
                reason=reason,
                conversation_context={"summary": context} if context else {}
            )
            db.add(ticket)
            await db.commit()
            await db.refresh(ticket)
            
        logger.info(f"Created escalation ticket {ticket.id} for reason: {reason}")
        return f"Successfully created escalation ticket #{ticket.id}. A human staff member will reach out shortly."
    except Exception as e:
        logger.error(f"Error creating escalation ticket: {str(e)}")
        return f"Error creating ticket: {str(e)}"

ESCALATION_TOOLS = [escalate_to_human]
