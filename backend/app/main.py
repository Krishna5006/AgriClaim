"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import init_db
from app.api import health
from app.config import settings
from app.middleware import (
    SecurityHeadersMiddleware,
    RateLimitMiddleware,
    ErrorSanitizationMiddleware,
    RequestLoggingMiddleware
)
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.app_env == "development" else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AgriClaim API",
    description="Voice-first crop loss intimation and evidence preparation assistant",
    version="1.0.0"
)

# CORS configuration
origins = [
    settings.frontend_url,
    "http://localhost",
    "http://localhost:80",
    "http://localhost:5173",  # Vite dev server
]

if settings.app_env == "development":
    # Allow all origins in development
    origins.append("*")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if settings.app_env == "production" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add security middlewares (order matters!)
# 1. Request logging (first to log everything)
app.add_middleware(RequestLoggingMiddleware)

# 2. Error sanitization (catch all errors)
app.add_middleware(ErrorSanitizationMiddleware)

# 3. Rate limiting (after logging, before business logic)
app.add_middleware(
    RateLimitMiddleware,
    requests_per_minute=60,  # 60 requests per minute per IP
    requests_per_hour=1000   # 1000 requests per hour per IP
)

# 4. Security headers (last, so they're added to all responses)
app.add_middleware(SecurityHeadersMiddleware)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])

# Import config router
from app.api import config
app.include_router(config.router, prefix="/api/config", tags=["config"])

# Import incidents router
from app.api import incidents
app.include_router(incidents.router, prefix="/api/incidents", tags=["incidents"])

# Import conversations router
from app.api import conversations
app.include_router(conversations.router, prefix="/api/incidents", tags=["conversations"])

# Import demo router
from app.api import demo
app.include_router(demo.router, prefix="/api/demo", tags=["demo"])

# Import evidence router
from app.api import evidence
app.include_router(evidence.router, prefix="/api/incidents", tags=["evidence"])

# Import weather router
from app.api import weather
app.include_router(weather.router, prefix="/api", tags=["weather"])

# Import reports router
from app.api import reports
app.include_router(reports.router, prefix="/api", tags=["reports"])


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("Starting AgriClaim API...")
    logger.info(f"Mode: {settings.ai_mode}")
    logger.info(f"Environment: {settings.app_env}")
    
    # Initialize database
    init_db()
    logger.info("Database initialized")
    
    # Log configuration status (without secrets)
    logger.info(f"LLM Provider: {settings.llm_provider}")
    logger.info(f"Weather Provider: {settings.weather_provider}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down AgriClaim API...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AgriClaim API",
        "version": "1.0.0",
        "docs": "/docs"
    }
