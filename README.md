# 🏥 Hospital Multi-Agent System

A sophisticated hospital assistant chatbot powered by 6 cooperating AI agents using **LangGraph**, **FastAPI**, and **Streamlit**. Designed as a high-performance, fault-tolerant B.Tech AI project.

## 🌟 Key Features

- **Multi-Agent Orchestration:** A central `Supervisor` agent routes queries to specialized sub-agents (`Appointment`, `Billing`, `Pharmacy`, `FAQ`, and `Escalation`).
- **Distributed API Fallbacks:** Employs a virtually invincible round-robin API quota system. It seamlessly switches models (Groq, Gemini, OpenRouter) and rotates API keys using Langchain's `with_fallbacks()` when rate limits (429) are encountered.
- **Perfect Chat Memory:** Leverages Langchain message parsing allowing the agents to instantly recall patient names, doctor references, and contextual data across multi-turn conversations.
- **Realistic Synthetic Database:** Features a 125+ KB SQLite database populated via `Faker` with 50+ doctors, realistic departments, simulated past/future appointments, pending invoices, and a robust pharmacy inventory of 20+ real medications.
- **No-Show Prediction ML:** Uses a pre-trained **XGBoost** model to dynamically predict patient no-show risks during the appointment booking process.
- **Dynamic Retrieval-Augmented Generation (RAG):** The FAQ Agent performs vector searches over hospital policies using `ChromaDB` and `sentence-transformers`, safeguarded by similarity thresholds to prevent hallucinations.
- **Strict Guardrails:** Robust FastAPI middleware and Regex filters block prompt injection attempts and strictly enforce a "No Clinical Advice" policy.
- **Premium User Interface:** A highly polished Streamlit frontend featuring modern typography, glassmorphism chat bubbles, and dynamic agent route tracing (e.g., `Route: 🩺 Supervisor ➡️ 📅 Appointment`).

## 🏗️ Architecture

```text
                     ┌────────────────────┐
                     │   Patient / Staff  │
                     │    (Chat UI)       │
                     └──────────┬──────────┘
                                │
                     ┌──────────▼──────────┐
                     │  SUPERVISOR AGENT   │
                     │  (Router/Orchestr.) │
                     └───┬────┬────┬───┬───┘
                         │    │    │   │
          ┌──────────────┘    │    │   └──────────────┐
          │                   │    │                  │
┌─────────▼────────┐ ┌───────▼──┐┌▼────────────┐ ┌───▼──────────┐
│ APPOINTMENT AGENT│ │ BILLING  ││ PHARMACY    │ │  FAQ AGENT   │
│ book/cancel      │ │ invoices,││ stock,      │ │ RAG over     │
│ + no-show ML     │ │ payments ││ refills     │ │ policy docs  │
└──────────────────┘ └──────────┘└─────────────┘ └──────────────┘
```

## 🧠 Code & Architecture Walkthrough

This project uses a highly modular design to keep the agents separated and easy to maintain. Here is how the system works behind the scenes:

### 1. The Multi-Agent Router (LangGraph)
When a user sends a message, it doesn't go straight to a generic LLM. Instead, it hits the **Supervisor Agent** (powered by LangGraph). 
The Supervisor acts as a traffic cop. It analyzes the intent of the message and routes it to one of four specialized sub-agents:
- **Appointment Agent:** Connects to the SQLite database to look up doctor schedules and book slots.
- **Billing Agent:** Connects to the SQLite database to look up pending invoices and record simulated payments.
- **Pharmacy Agent:** Connects to the database to check medicine stock levels and prices.
- **FAQ Agent:** Uses Retrieval-Augmented Generation (RAG) to answer questions about hospital policy.

*Why do this?* By splitting the AI into smaller specialized agents, we prevent "hallucinations" (the AI making things up). The Pharmacy Agent doesn't even have access to the Appointment tools, making the system much safer and more predictable.

### 2. Why XGBoost for No-Show Prediction?
When the Appointment Agent books a slot, it automatically triggers a Machine Learning model to calculate the probability that the patient will "no-show" (miss their appointment).
- **Why XGBoost?** XGBoost (Extreme Gradient Boosting) is an industry-standard decision-tree-based algorithm. It is heavily favored over Deep Learning (Neural Networks) for this specific task because it excels at handling structured, tabular data (like age, scheduling gaps, and historical no-shows). It trains incredibly fast, requires very little parameter tuning to get great baseline results, and provides high interpretability (we can easily see *which* features impacted the score), which is crucial in healthcare administration.
- The model was trained on synthetic data mirroring the famous Kaggle medical no-show dataset. Features like `scheduling_gap_days` and `prior_no_shows` are dynamically extracted from the database during booking and fed directly into the model inference script (`backend/app/ml/predict.py`).

### 3. API Fallback System (`llm_factory.py`)
Free-tier AI APIs (like Gemini or Groq) have strict rate limits. Because a single multi-agent conversation turn requires 3-4 LLM API calls behind the scenes (one for the router, one for the sub-agent, one for the tool evaluation), standard API keys get instantly exhausted, throwing a `429 Too Many Requests` error.
To solve this, `llm_factory.py` implements a round-robin API key distributor using Langchain's `.with_fallbacks()` logic. If the primary model/key fails, the system instantly and silently retries with the next model/key in the `.env` file, creating a highly resilient system.

---

## 🚀 Quick Setup Instructions

1. **Clone the repository & enter the folder**
2. **Create a virtual environment:** 
   ```cmd
   python -m venv venv
   ```
3. **Activate the virtual environment:**
   ```cmd
   venv\Scripts\activate
   ```
4. **Install dependencies:** 
   ```cmd
   pip install -r requirements.txt
   ```
5. **Set up Environment Variables:**
   - Create a file named `.env` in the root folder based on `.env.example`.
   - Add your API keys for Gemini, Groq, and OpenRouter (comma-separated if using multiple keys per provider).
6. **Initialize the Knowledge Base & Database:** 
   *(Run this once to generate fake patient/hospital data and embed the FAQ documents into ChromaDB)*
   ```cmd
   set PYTHONPATH=backend
   python backend\scripts\populate_db_realistic.py
   python backend\generate_kb.py
   python backend\app\rag\ingest.py
   ```

---

## 🏃‍♂️ How to Run the Application

You will need to open **two separate terminal windows** (CMD or PowerShell).

### Terminal 1: Start the Backend (FastAPI)
This runs the AI agents and the database connection.
```cmd
venv\Scripts\activate
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*(Wait until you see `Uvicorn running on http://0.0.0.0:8000`)*

### Terminal 2: Start the Frontend (Streamlit)
This runs the Chat UI where you actually talk to the bot.
```cmd
venv\Scripts\activate
streamlit run frontend\streamlit_app.py
```
*(Your browser will automatically open to `http://localhost:8501`)*

## 🛡️ Testing & Scenarios
Refer to `test scenarios.md` for a comprehensive list of inputs to test the multi-agent routing, context memory, and safety guardrails.
kevin.....
