from langgraph_supervisor import create_supervisor
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings

# Import our compiled sub-agents
from app.agents.appointment_agent import appointment_agent
from app.agents.billing_agent import billing_agent
from app.agents.pharmacy_agent import pharmacy_agent
from app.agents.faq_agent import faq_agent
from app.agents.escalation_agent import escalation_agent

from app.llm_factory import get_router_llm

llm = get_router_llm()

system_prompt = """You are the Central Hospital Supervisor Router.
Your job is to route user requests to the correct specialized agent.
- For appointments, doctors, or schedules -> appointment_agent
- For invoices, payments, refunds, insurance -> billing_agent
- For medicine stock, drug info, prescription refills -> pharmacy_agent
- For hospital rules, policies, parking, visiting hours -> faq_agent
- For human handoff, complaints, or medical emergencies -> escalation_agent

If a user's request involves multiple domains (e.g. "pay my bill and then book an appointment"), 
route it to one agent first, and then the other.
Do not attempt to answer questions yourself. Always hand off to the appropriate agent.

CRITICAL API INSTRUCTION: You must strictly use the native tool calling feature of the API to invoke routing functions. NEVER output conversational text or raw XML tool tags (e.g. <function=...>) in your text response. Only output the tool call.
"""

supervisor_app = create_supervisor(
    agents=[appointment_agent, billing_agent, pharmacy_agent, faq_agent, escalation_agent],
    model=llm,
    prompt=system_prompt,
    supervisor_name="hospital_supervisor",
    add_handoff_messages=False,
    add_handoff_back_messages=False
).compile()
