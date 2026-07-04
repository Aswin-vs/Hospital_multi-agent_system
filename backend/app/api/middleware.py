from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse

# Set up rate limiter
limiter = Limiter(key_func=get_remote_address)

# Max request size (e.g. 1MB)
MAX_REQUEST_SIZE = 1 * 1024 * 1024

def setup_middleware(app: FastAPI):
    # Add CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], # For dev, allow all. In prod, lock this down.
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Add slowapi limiter to app
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # Middleware for request size limits
    @app.middleware("http")
    async def limit_request_size(request: Request, call_next):
        if request.headers.get("content-length"):
            content_length = int(request.headers.get("content-length"))
            if content_length > MAX_REQUEST_SIZE:
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={"detail": "Request body too large"}
                )
        response = await call_next(request)
        return response
