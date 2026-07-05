from pydantic_settings import BaseSettings
from pydantic import Field

import os
# __file__ is backend/app/config.py
# 1. dirname = backend/app
# 2. dirname = backend
# 3. dirname = Hospital_multi-agent_system (ROOT)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, "hospital.db")
CHROMA_PATH = os.path.join(BASE_DIR, "chroma_store")

class Settings(BaseSettings):
    gemini_model: str = Field(default="gemini-2.5-flash", validation_alias="GEMINI_MODEL")
    groq_model: str = Field(default="llama-3.1-8b-instant", validation_alias="GROQ_MODEL")
    openrouter_model: str = Field(default="meta-llama/llama-3.1-8b-instruct:free", validation_alias="OPENROUTER_MODEL")
    
    fallback_order_router: str = Field(default="groq, gemini, openrouter", validation_alias="FALLBACK_ORDER_ROUTER")
    fallback_order_appointment: str = Field(default="gemini, openrouter", validation_alias="FALLBACK_ORDER_APPOINTMENT")
    fallback_order_billing: str = Field(default="gemini", validation_alias="FALLBACK_ORDER_BILLING")
    fallback_order_pharmacy: str = Field(default="gemini", validation_alias="FALLBACK_ORDER_PHARMACY")
    fallback_order_faq: str = Field(default="gemini", validation_alias="FALLBACK_ORDER_FAQ")
    fallback_order_escalation: str = Field(default="gemini", validation_alias="FALLBACK_ORDER_ESCALATION")

    all_gemini_keys: str = Field(default="", validation_alias="ALL_GEMINI_KEYS")
    all_groq_keys: str = Field(default="", validation_alias="ALL_GROQ_KEYS")
    all_openrouter_keys: str = Field(default="", validation_alias="ALL_OPENROUTER_KEYS")
    
    database_url: str = Field(default=f"sqlite:///{DB_PATH}", validation_alias="DATABASE_URL")
    chroma_persist_dir: str = Field(default=CHROMA_PATH, validation_alias="CHROMA_PERSIST_DIR")
    
    twilio_account_sid: str = Field(default="", validation_alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(default="", validation_alias="TWILIO_AUTH_TOKEN")
    twilio_whatsapp_from: str = Field(default="whatsapp:+14155238886", validation_alias="TWILIO_WHATSAPP_FROM")
    
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")

    class Config:
        # Look for .env in the current dir, and in the parent dir (if running from backend/)
        env_file = (".env", "../.env")
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
