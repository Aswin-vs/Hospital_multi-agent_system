from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_chat import router as chat_router

app = FastAPI(
    title="Hospital Multi-Agent API",
    description="Backend for the Multi-Agent Hospital Assistant",
    version="1.0.0"
)

from app.api.middleware import setup_middleware

setup_middleware(app)

app.include_router(chat_router, prefix="/api/v1")

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
