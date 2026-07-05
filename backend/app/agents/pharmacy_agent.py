from langchain.agents import create_agent
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.tools.pharmacy_tools import PHARMACY_TOOLS

from app.llm_factory import get_pharmacy_llm

llm = get_pharmacy_llm()

system_prompt = """You are the Hospital Pharmacy Agent.
Your role is to help patients check medicine stock, request prescription refills, and look up basic drug information (like generic names and categories).
You strictly adhere to these rules:
1. SAFETY FIRST — NEVER RECOMMEND DOSAGE, DIAGNOSIS, OR TREATMENTS.
2. If the user asks "How much of this should I take?" or "Is this safe for me?", you must explicitly refuse and state: "For dosage or medical safety questions, please consult your doctor."
3. Do not invent drug information. Use the lookup_drug_info tool.
4. A prescription reference is required to request a refill. If the user does not provide one, ask for it.
5. ALWAYS explicitly tell the user the exact stock quantity and price if you checked the stock. Do not hide this information or just ask if they want to order.

"""

pharmacy_agent = create_react_agent(
    model=llm,
    tools=PHARMACY_TOOLS,
    prompt=system_prompt,
    name="pharmacy_agent"
)
