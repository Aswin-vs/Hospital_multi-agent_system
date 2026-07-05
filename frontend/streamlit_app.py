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

# Premium Aesthetic CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&display=swap');
    
    /* Apply Outfit font only to text elements, protecting icon fonts */
    .stMarkdown, h1, h2, h3, h4, h5, h6, .stTextInput label, .stSidebar {
        font-family: 'Outfit', sans-serif !important;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #e2e8f0;
    }
    
    /* Header styling */
    h1 {
        background: -webkit-linear-gradient(45deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-weight: 600;
        margin-bottom: 0 !important;
    }
    
    .stMarkdown p {
        font-size: 1.05rem;
    }
    
    /* Chat Input Container */
    .stChatFloatingInputContainer {
        padding-bottom: 30px;
        background: transparent !important;
    }
    
    /* Chat Messages Glassmorphism */
    .stChatMessage {
        border-radius: 20px;
        padding: 15px 20px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .stChatMessage:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.4);
    }
    
    /* User Message Specifics */
    div[data-testid="stChatMessage"]:nth-child(odd) {
        background: rgba(59, 130, 246, 0.1);
        border-left: 4px solid #3b82f6;
    }
    
    /* Agent Message Specifics */
    div[data-testid="stChatMessage"]:nth-child(even) {
        background: rgba(139, 92, 246, 0.1);
        border-left: 4px solid #8b5cf6;
    }
    
    /* Route Badges */
    div[data-testid="stCaptionContainer"] {
        opacity: 0.9;
        font-size: 0.9rem;
        background: rgba(0,0,0,0.2);
        padding: 5px 12px;
        border-radius: 12px;
        display: inline-block;
        margin-top: 10px;
        border: 1px solid rgba(255,255,255,0.1);
        color: #94a3b8;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.95);
        border-right: 1px solid rgba(255,255,255,0.05);
    }
</style>
""", unsafe_allow_html=True)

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
        if "trace" in message and message["trace"]:
            trace_badges = [get_badge(a) for a in message["trace"]]
            st.caption(f"Route: {' ➡️ '.join(trace_badges)}")
        elif "agent" in message:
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
                    
                # Format history for backend
                # Exclude the very last message since it's the current prompt we just appended
                history = []
                for msg in st.session_state.messages[:-1]:
                    history.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
                payload["history"] = history
                
                response = requests.post(API_URL, json=payload, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    reply = data.get("reply", "No reply received.")
                    active_agent = data.get("active_agent", "Unknown")
                    trace = data.get("trace", [])
                    
                    st.markdown(reply)
                    
                    # Display the Agent Trace if available
                    if trace:
                        trace_badges = [get_badge(a) for a in trace]
                        trace_str = " ➡️ ".join(trace_badges)
                        st.caption(f"Route: {trace_str}")
                    else:
                        st.caption(f"Answered by: **{get_badge(active_agent)}**")
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": reply,
                        "agent": active_agent,
                        "trace": trace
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
