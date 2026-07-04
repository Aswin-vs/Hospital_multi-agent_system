from langchain.agents import create_agent
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.tools.escalation_tools import ESCALATION_TOOLS

llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model_agent,
    google_api_key=settings.google_api_key,
    temperature=0.0
)

system_prompt = """You are the Hospital Escalation Agent.
Your ONLY job is to handle requests that require a human staff member.
You must use the `escalate_to_human` tool to generate a support ticket for the user.
Once the ticket is created, reassure the user that a human will contact them shortly and politely end the conversation.
Do NOT attempt to solve medical emergencies yourself. Always escalate.
"""

escalation_agent = create_react_agent(
    model=llm,
    tools=ESCALATION_TOOLS,
    prompt=system_prompt,
    name="escalation_agent"
)
