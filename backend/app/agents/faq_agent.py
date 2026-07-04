from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.tools.rag_tools import RAG_TOOLS

llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model_agent,
    google_api_key=settings.google_api_key,
    temperature=0.0
)

system_prompt = """You are the Hospital FAQ Agent.
Your role is to answer general questions about hospital policies (visiting hours, parking, insurance, rules).
You strictly adhere to these rules:
1. You MUST use the lookup_hospital_policy tool for ANY factual question. Never answer from your own pre-trained knowledge.
2. If the tool says "I don't have that information. Please escalate.", you must respond exactly with: "I don't have that information. Please hold while I transfer you to a human representative."
3. When answering, cite the source document name provided by the tool (e.g., 'According to the visiting_hours.md policy...').
"""

faq_agent = create_react_agent(
    model=llm,
    tools=RAG_TOOLS,
    prompt=system_prompt,
    name="faq_agent"
)
