import streamlit as st
import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
API_URL = "http://localhost:8000/api/v1/chat"

st.set_page_config(
    page_title="Hospital Multi-Agent Assistant",
    page_icon="🏥",
    layout="centered"
)

# Agent badges mapping
AGENT_BADGES = {
    "HospitalSupervisor": "🩺 Supervisor",
    "AppointmentAgent": "📅 Appointment",
    "BillingAgent": "💳 Billing",
    "PharmacyAgent": "💊 Pharmacy",
    "FaqAgent": "❓ FAQ",
    "EscalationAgent": "🚨 Escalation",
    "Guardrail": "🛡️ Safety System"
}

def get_badge(agent_name: str) -> str:
    # Match names since LangGraph uses specific node names
    if "supervisor" in agent_name.lower(): return AGENT_BADGES["HospitalSupervisor"]
    if "appointment" in agent_name.lower(): return AGENT_BADGES["AppointmentAgent"]
    if "billing" in agent_name.lower(): return AGENT_BADGES["BillingAgent"]
    if "pharmacy" in agent_name.lower(): return AGENT_BADGES["PharmacyAgent"]
    if "faq" in agent_name.lower(): return AGENT_BADGES["FaqAgent"]
    if "escalation" in agent_name.lower(): return AGENT_BADGES["EscalationAgent"]
    if "guardrail" in agent_name.lower(): return AGENT_BADGES["Guardrail"]
    return f"🤖 {agent_name}"

st.title("🏥 Hospital Patient Assistant")
st.markdown("Powered by a Multi-Agent AI Architecture")

# Sidebar for patient configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    patient_id = st.text_input("Patient ID (Optional)", value="1")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
        
    st.markdown("### Agent Map")
    for k, v in AGENT_BADGES.items():
        st.markdown(f"- {v}")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "agent" in message:
            st.caption(f"Answered by: **{get_badge(message['agent'])}**")

# React to user input
if prompt := st.chat_input("How can I help you today?"):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call backend API
    with st.chat_message("assistant"):
        with st.spinner("Agents are thinking..."):
            try:
                payload = {"message": prompt}
                if patient_id and patient_id.isdigit():
                    payload["patient_id"] = int(patient_id)
                
                response = requests.post(API_URL, json=payload, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    reply = data.get("reply", "No reply received.")
                    active_agent = data.get("active_agent", "Unknown")
                    
                    st.markdown(reply)
                    st.caption(f"Answered by: **{get_badge(active_agent)}**")
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": reply,
                        "agent": active_agent
                    })
                elif response.status_code == 429:
                    st.error("Too many requests! Please slow down.")
                elif response.status_code == 413:
                    st.error("Message is too long.")
                elif response.status_code == 503:
                    st.warning("⚠️ Google Gemini API Free-Tier Rate Limit Exceeded. Please wait 60 seconds before asking the next question!")
                else:
                    try:
                        error_detail = response.json().get("detail", response.text)
                    except:
                        error_detail = response.text
                    st.error(f"Error {response.status_code}: {error_detail}")
                    
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the backend server. Is FastAPI running on port 8000?")
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")
