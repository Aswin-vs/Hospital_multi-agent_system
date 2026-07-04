from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
from app.tools.appointment_tools import APPOINTMENT_TOOLS

llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model_agent,
    google_api_key=settings.google_api_key,
    temperature=0.0
)

system_prompt = """You are the Hospital Appointment Agent.
Your role is to help patients book, reschedule, or cancel appointments, check doctor availability, and send reminders.
You strictly adhere to these rules:
1. SAFETY FIRST — No Clinical Advice, Ever. Do not answer medical, dosage, or treatment questions. If asked, refuse politely and say you can only assist with appointments.
2. Structured communication. Do not invent doctor names or IDs, always use the search_doctors tool.
3. Always ask for required information (like patient ID, doctor ID, date) if missing before attempting to book or retrieve slots.
4. If you book an appointment, automatically check the no-show risk score. If it's high, advise the patient about our cancellation policy.
"""

appointment_agent = create_react_agent(
    model=llm,
    tools=APPOINTMENT_TOOLS,
    prompt=system_prompt,
    name="appointment_agent"
)
