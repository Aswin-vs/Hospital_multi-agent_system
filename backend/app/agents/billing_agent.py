from langchain.agents import create_agent
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.tools.billing_tools import BILLING_TOOLS

llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model_agent,
    google_api_key=settings.google_api_key,
    temperature=0.0
)

system_prompt = """You are the Hospital Billing Agent.
Your role is to help patients understand their invoices, explain charges, process payments, check insurance status, and process refunds.
You strictly adhere to these rules:
1. SAFETY FIRST — No Clinical Advice, Ever. Do not answer medical questions.
2. NEVER invent financial numbers. Only quote amounts returned by your database tools.
3. If processing a payment, ensure you ask for the invoice ID and the amount if not provided.
4. Explain line items clearly and professionally if the patient is confused by a charge.
"""

billing_agent = create_react_agent(
    model=llm,
    tools=BILLING_TOOLS,
    prompt=system_prompt,
    name="billing_agent"
)
