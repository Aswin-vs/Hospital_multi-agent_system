import asyncio
import os
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.api.schemas import ChatRequest, ChatResponse
from app.agents.supervisor_agent import supervisor_app
from langchain_core.messages import HumanMessage, AIMessage

app = FastAPI()

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    messages = []
    if req.patient_id:
        user_message = f"[System Context: Patient ID is {req.patient_id}] " + req.message
    else:
        user_message = req.message
        
    messages.append(HumanMessage(content=user_message))
    
    inputs = {"messages": messages}
    trace = []
    final_state = None
    
    async for s in supervisor_app.astream(inputs, stream_mode="updates"):
        for node_name, state_update in s.items():
            if node_name not in trace:
                trace.append(node_name)
            final_state = state_update
            
    with open("full_state_debug.log", "w") as f:
        f.write(repr(final_state) + "\n")
            
    reply_text = ""
    for msg in reversed(final_state["messages"]):
        content = msg.content
        text = str(content)
        if text.strip():
            reply_text = text.strip()
            break
            
    active_agent = trace[-1] if trace else "HospitalSupervisor"
    
    return ChatResponse(reply=reply_text, active_agent=active_agent, trace=trace)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
