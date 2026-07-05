import asyncio
import os
os.environ["FALLBACK_ORDER_SUPERVISOR"] = "groq"
os.environ["FALLBACK_ORDER_APPOINTMENT"] = "groq"

from app.agents.supervisor_agent import supervisor_app
from langchain_core.messages import HumanMessage

async def test_supervisor():
    inputs = {"messages": [HumanMessage(content="Who are the cardiologists available at the hospital?")]}
    
    final_state = None
    async for s in supervisor_app.astream(inputs, stream_mode="updates"):
        for node_name, state_update in s.items():
            final_state = state_update
            
    with open("supervisor_test.log", "w") as f:
        for m in final_state["messages"]:
            f.write(repr(m) + "\n")

asyncio.run(test_supervisor())
