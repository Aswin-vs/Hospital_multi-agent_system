import asyncio
import os
os.environ["FALLBACK_ORDER_SUPERVISOR"] = "gemini"
os.environ["FALLBACK_ORDER_APPOINTMENT"] = "gemini"

from app.agents.supervisor_agent import supervisor_app
from langchain_core.messages import HumanMessage

async def test_supervisor():
    inputs = {"messages": [HumanMessage(content="Who are the cardiologists available at the hospital?")]}
    
    final_state = None
    async for s in supervisor_app.astream(inputs, stream_mode="updates"):
        for node_name, state_update in s.items():
            final_state = state_update
            
    print("FINAL STATE MESSAGES:")
    for m in final_state["messages"]:
        print(type(m).__name__, ":", m.content[:200], "...")
        if hasattr(m, 'tool_calls'):
            print("  tool_calls:", m.tool_calls)

asyncio.run(test_supervisor())
