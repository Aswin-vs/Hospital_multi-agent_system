from fastapi import APIRouter, HTTPException
from app.api.schemas import ChatRequest, ChatResponse
from app.agents.supervisor_agent import supervisor_app
from langchain_core.messages import HumanMessage
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

from app.api.middleware import limiter
from fastapi import Request

@router.post("/chat", response_model=ChatResponse)
@limiter.limit("10/minute")
async def chat_endpoint(req: ChatRequest, request: Request):
    """
    Main chat endpoint.
    Routes to the Supervisor agent which orchestrates the sub-agents.
    """
    try:
        from app.guardrails.injection_filter import check_injection
        from app.guardrails.medical_refusal import check_medical_refusal
        from app.agents.escalation_agent import escalation_agent
        
        # Prepend patient ID context if provided
        user_message = req.message
        
        # 1. Guardrail: Prompt Injection
        if check_injection(user_message):
            logger.warning(f"Injection blocked for patient {req.patient_id}")
            return ChatResponse(
                reply="I cannot process that request. Please keep your queries related to hospital services.",
                active_agent="Guardrail"
            )
            
        # 2. Guardrail: Medical Refusal (Force Escalation)
        if check_medical_refusal(user_message):
            logger.warning(f"Medical question detected for patient {req.patient_id}. Escalating directly.")
            inputs = {"messages": [HumanMessage(content=user_message)]}
            result = await escalation_agent.ainvoke(inputs)
            content = result["messages"][-1].content
            if isinstance(content, list):
                last_msg = " ".join([m.get("text", "") for m in content if isinstance(m, dict)])
            else:
                last_msg = str(content)
                
            return ChatResponse(
                reply=last_msg,
                active_agent="EscalationAgent"
            )
        
        if req.patient_id:
            user_message = f"[System Context: Patient ID is {req.patient_id}] " + user_message
         # Process using supervisor
        inputs = {"messages": [HumanMessage(content=user_message)]}
        result = await supervisor_app.ainvoke(inputs)
        
        # Get the final message content
        content = result["messages"][-1].content
        if isinstance(content, list):
            reply_text = " ".join([m.get("text", "") for m in content if isinstance(m, dict)])
        else:
            reply_text = str(content)
            
        # Extract active agent if available (supervisor usually updates this in state)
        # For prototype, we'll just pull the name of the last tool/node used
        active_agent = result.get("active_agent", "HospitalSupervisor")
        
        return ChatResponse(
            reply=reply_text,
            active_agent=active_agent
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            raise HTTPException(
                status_code=503,
                detail="Google Gemini API rate limit exceeded. Please wait 1 minute before trying again."
            )
        raise HTTPException(status_code=500, detail="Internal server error while processing chat.")
