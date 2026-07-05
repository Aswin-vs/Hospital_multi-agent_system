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
        
        from langchain_core.messages import AIMessage
        
        # 3. Build Chat History
        messages = []
        if req.history:
            # Keep only last 10 messages to avoid context explosion
            for msg in req.history[-10:]:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))

        if req.patient_id:
            user_message = f"[System Context: Patient ID is {req.patient_id}] " + user_message
            
        messages.append(HumanMessage(content=user_message))
        
        # Process using supervisor and capture the routing trace
        inputs = {"messages": messages}
        trace = []
        final_state = None
        
        async for s in supervisor_app.astream(inputs, stream_mode="updates"):
            for node_name, state_update in s.items():
                if node_name not in trace:  # Only append unique nodes in order
                    trace.append(node_name)
                final_state = state_update
        
        # Get the final message content by searching backwards for actual text
        reply_text = ""
        for msg in reversed(final_state["messages"]):
            content = msg.content
            if isinstance(content, list):
                text = " ".join([m.get("text", "") for m in content if isinstance(m, dict)])
            else:
                text = str(content)
            
            if text.strip():
                reply_text = text.strip()
                break
                
        # Debugging: Dump final_state to file
        try:
            import json
            with open("state_debug.log", "w") as f:
                f.write(repr(final_state) + "\n")
        except Exception:
            pass
            
        # Extract active agent (the last node in the trace, or supervisor)
        active_agent = trace[-1] if trace else "HospitalSupervisor"
        
        return ChatResponse(
            reply=reply_text,
            active_agent=active_agent,
            trace=trace
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            raise HTTPException(
                status_code=503,
                detail="Google Gemini API rate limit exceeded. Please wait 1 minute before trying again."
            )
        raise HTTPException(status_code=500, detail="Internal server error while processing chat.")
