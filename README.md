# 🏥 Hospital Multi-Agent System

A sophisticated hospital assistant chatbot powered by 5 cooperating AI agents (Supervisor, Appointment, Billing, Pharmacy, and FAQ) using **LangGraph** and **FastAPI**.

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
   - Create a file named `.env` in the root folder.
   - Add your API keys (see `.env.example` if available, or ask the developer for the required keys).
6. **Initialize the Database:** 
   *(Run this once to generate fake patient/hospital data)*
   ```cmd
   set PYTHONPATH=backend
   python backend\app\db\seed.py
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
