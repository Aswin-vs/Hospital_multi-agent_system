from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    google_api_key: str = Field(default="", validation_alias="GOOGLE_API_KEY")
    gemini_model_agent: str = Field(default="gemini-3.5-flash", validation_alias="GEMINI_MODEL_AGENT")
    gemini_model_router: str = Field(default="gemini-3.5-flash", validation_alias="GEMINI_MODEL_ROUTER")
    
    database_url: str = Field(default="sqlite:///./hospital.db", validation_alias="DATABASE_URL")
    chroma_persist_dir: str = Field(default="./chroma_store", validation_alias="CHROMA_PERSIST_DIR")
    
    twilio_account_sid: str = Field(default="", validation_alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(default="", validation_alias="TWILIO_AUTH_TOKEN")
    twilio_whatsapp_from: str = Field(default="whatsapp:+14155238886", validation_alias="TWILIO_WHATSAPP_FROM")
    
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
