"""Health check endpoint."""
from fastapi import APIRouter
from app.config import is_live_ai_available, settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns basic health status and current operating mode.
    """
    return {
        "status": "ok",
        "mode": settings.ai_mode,
        "app_env": settings.app_env
    }


@router.get("/config/status")
async def config_status():
    """
    Get configuration status.
    
    Returns safe capability information without exposing secrets.
    """
    return {
        "mode": settings.ai_mode,
        "live_ai_available": is_live_ai_available(),
        "speech_available": True,  # Always available (demo or live)
        "weather_available": True,  # Always available (demo or live)
        "report_generation_available": True
    }
