"""Configuration API endpoints."""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Literal
from app.config import settings, is_live_ai_available, is_live_speech_available
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


class ModeStatus(BaseModel):
    """Current mode status."""
    current_mode: Literal["demo", "live"]
    can_use_live_ai: bool
    can_use_live_speech: bool
    llm_provider: str
    weather_provider: str
    warnings: list[str] = []


class ModeToggleRequest(BaseModel):
    """Request to toggle mode."""
    mode: Literal["demo", "live"]


@router.get("/mode", response_model=ModeStatus)
async def get_mode_status():
    """
    Get current operating mode and capabilities.
    
    Returns information about:
    - Current mode (demo or live)
    - Whether live AI is available (API keys configured)
    - Whether live speech is available
    - Which providers are configured
    - Any warnings about configuration
    """
    warnings = []
    
    # Check live mode availability
    can_live_ai = is_live_ai_available()
    can_live_speech = is_live_speech_available()
    
    if settings.ai_mode == "live":
        if not can_live_ai:
            warnings.append("Live AI mode requested but API keys not configured. Using demo mode.")
        if not can_live_speech:
            warnings.append("Live speech requested but API keys not configured. Using demo transcription.")
    
    return ModeStatus(
        current_mode=settings.ai_mode,
        can_use_live_ai=can_live_ai,
        can_use_live_speech=can_live_speech,
        llm_provider=settings.llm_provider,
        weather_provider=settings.weather_provider,
        warnings=warnings
    )


@router.post("/mode/toggle", response_model=ModeStatus)
async def toggle_mode(request: ModeToggleRequest):
    """
    Toggle between demo and live mode.
    
    Note: This changes the runtime setting but does NOT persist to .env file.
    The mode will revert to .env setting on application restart.
    
    Args:
        request: Mode to switch to (demo or live)
        
    Returns:
        Updated mode status
        
    Raises:
        400: If trying to enable live mode without API keys
    """
    requested_mode = request.mode
    
    # Validate live mode availability
    if requested_mode == "live":
        if not is_live_ai_available() and not is_live_speech_available():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot enable live mode: No API keys configured. Set GEMINI_API_KEY or OPENAI_API_KEY in .env file."
            )
        
        logger.info("Switching to LIVE mode")
    else:
        logger.info("Switching to DEMO mode")
    
    # Update runtime setting
    settings.ai_mode = requested_mode
    
    # Return new status
    return await get_mode_status()


@router.get("/health/detailed", response_model=dict)
async def detailed_health():
    """
    Detailed health check with provider status.
    
    Returns detailed information about:
    - Application mode
    - Provider configurations
    - API key availability (without exposing keys)
    - System status
    """
    return {
        "status": "healthy",
        "app_env": settings.app_env,
        "mode": {
            "current": settings.ai_mode,
            "live_ai_available": is_live_ai_available(),
            "live_speech_available": is_live_speech_available()
        },
        "providers": {
            "llm": {
                "configured": settings.llm_provider,
                "api_key_set": bool(
                    settings.gemini_api_key if settings.llm_provider == "gemini" 
                    else settings.openai_api_key
                )
            },
            "speech": {
                "configured": settings.speech_provider,
                "api_key_set": (
                    bool(settings.gemini_api_key) if settings.speech_provider == "gemini"
                    else bool(settings.openai_api_key) if settings.speech_provider == "openai"
                    else True
                )
            },
            "weather": {
                "configured": settings.weather_provider,
                "api_key_required": False  # Open-Meteo is free
            }
        },
        "database": {
            "url": settings.database_url.split("///")[-1] if ":///" in settings.database_url else "configured"
        },
        "uploads": {
            "directory": settings.upload_dir,
            "max_size_mb": settings.max_upload_mb
        }
    }


@router.get("/providers", response_model=dict)
async def list_providers():
    """
    List all available providers and their status.
    
    Returns information about which providers are:
    - Available (installed)
    - Configured (API keys set)
    - Active (currently in use)
    """
    return {
        "ai_providers": {
            "mock": {
                "available": True,
                "configured": True,
                "active": settings.ai_mode == "demo",
                "description": "Demo mode with pattern-based extraction"
            },
            "gemini": {
                "available": True,
                "configured": bool(settings.gemini_api_key),
                "active": settings.ai_mode == "live" and settings.llm_provider == "gemini" and bool(settings.gemini_api_key),
                "description": "Google Gemini 1.5 Flash"
            },
            "openai": {
                "available": False,  # Not implemented yet
                "configured": bool(settings.openai_api_key),
                "active": False,
                "description": "OpenAI GPT (not yet implemented)"
            }
        },
        "speech_providers": {
            "mock": {
                "available": True,
                "configured": True,
                "active": settings.ai_mode == "demo",
                "description": "Demo mode with pre-recorded transcripts"
            },
            "gemini": {
                "available": True,
                "configured": bool(settings.gemini_api_key),
                "active": settings.ai_mode == "live" and settings.speech_provider == "gemini" and bool(settings.gemini_api_key),
                "description": "Google Gemini 1.5 Flash (multimodal audio)"
            },
            "whisper": {
                "available": True,
                "configured": bool(settings.openai_api_key),
                "active": settings.ai_mode == "live" and settings.speech_provider == "openai" and bool(settings.openai_api_key),
                "description": "OpenAI Whisper API"
            }
        },
        "weather_providers": {
            "mock": {
                "available": True,
                "configured": True,
                "active": settings.weather_provider == "mock",
                "description": "Demo mode with simulated weather data"
            },
            "open_meteo": {
                "available": True,
                "configured": True,  # No API key required
                "active": settings.weather_provider == "open_meteo",
                "description": "Open-Meteo historical weather API (free)"
            }
        }
    }
