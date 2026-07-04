# Hospital Multi-Agent System

A hospital assistant chatbot powered by 5 cooperating AI agents using LangGraph and FastAPI.

## Setup Instructions

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill in the values.
6. Run database migrations / seed: `python backend/app/db/seed.py`
7. Start the server: `cd backend && uvicorn app.main:app --reload`
