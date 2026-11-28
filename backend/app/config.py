"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings
from typing import Literal
import os


class Settings(BaseSettings):
    """Application settings with defaults for all values."""
    
    # Application mode
    ai_mode: Literal["demo", "live"] = "demo"
    
    # LLM Provider
    llm_provider: Literal["gemini", "openai"] = "gemini"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    
    # Speech Provider
    speech_provider: Literal["openai", "gemini", "mock"] = "gemini"
    
    # Weather Provider
    weather_provider: Literal["open_meteo", "mock"] = "open_meteo"
    
    # Database
    database_url: str = "sqlite:///./data/agriclaim.db"
    
    # Upload Configuration
    upload_dir: str = "./data/uploads"
    max_upload_mb: int = 10
    
    # Application Environment
    app_env: Literal["development", "production"] = "development"
    
    # CORS
    frontend_url: str = "http://localhost"
    
    # Security
    secret_key: str = "dev-secret-key-change-in-production"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings


def is_live_ai_available() -> bool:
    """Check if live AI mode is properly configured."""
    if settings.ai_mode != "live":
        return False
    
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        return True
    
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return True
    
    return False


def is_live_speech_available() -> bool:
    """Check if live speech transcription is properly configured."""
    if settings.ai_mode != "live":
        return False
    
    if settings.speech_provider == "openai" and settings.openai_api_key:
        return True
    
    if settings.speech_provider == "gemini" and settings.gemini_api_key:
        return True
    
    return False


def get_ai_provider():
    """Get the appropriate AI provider based on configuration."""
    from app.services.ai.base import BaseAIProvider
    from app.services.ai.mock import MockAIProvider
    
    if settings.ai_mode == "live" and is_live_ai_available():
        # Import here to avoid circular dependency
        try:
            if settings.llm_provider == "gemini":
                from app.services.ai.gemini import GeminiAIProvider
                import logging
                logging.info("Using Gemini AI provider (live mode)")
                return GeminiAIProvider()
            elif settings.llm_provider == "openai":
                # Future: OpenAI GPT provider
                import logging
                logging.warning("OpenAI provider not yet implemented, falling back to mock")
                return MockAIProvider()
        except ValueError as e:
            import logging
            logging.warning(f"Live AI provider initialization failed: {e}")
            logging.warning("Falling back to mock provider")
            return MockAIProvider()
        except ImportError as e:
            import logging
            logging.warning(f"AI provider import failed: {e}")
            logging.warning("Falling back to mock provider")
            return MockAIProvider()
    
    import logging
    logging.info("Using Mock AI provider (demo mode)")
    return MockAIProvider()


def get_speech_provider():
    """Get the appropriate speech provider based on configuration."""
    from app.services.speech.base import BaseSpeechProvider
    from app.services.speech.mock import MockSpeechProvider
    
    if settings.ai_mode == "live" and is_live_speech_available():
        try:
            if settings.speech_provider == "openai":
                from app.services.speech.whisper import WhisperSpeechProvider
                import logging
                logging.info("Using Whisper (OpenAI) speech provider (live mode)")
                return WhisperSpeechProvider()
            elif settings.speech_provider == "gemini":
                from app.services.speech.gemini import GeminiSpeechProvider
                import logging
                logging.info("Using Gemini speech provider (live mode)")
                return GeminiSpeechProvider()
        except ValueError as e:
            import logging
            logging.warning(f"Live speech provider initialization failed: {e}")
            logging.warning("Falling back to mock provider")
            return MockSpeechProvider()
        except ImportError as e:
            import logging
            logging.warning(f"Speech provider import failed: {e}")
            logging.warning("Falling back to mock provider")
            return MockSpeechProvider()
    
    import logging
    logging.info("Using Mock speech provider (demo mode)")
    return MockSpeechProvider()


def get_weather_provider():
    """Get the appropriate weather provider based on configuration."""
    from app.services.weather.base import BaseWeatherProvider
    from app.services.weather.mock import MockWeatherProvider
    from app.services.weather.open_meteo import OpenMeteoWeatherProvider
    
    if settings.weather_provider == "open_meteo":
        return OpenMeteoWeatherProvider()
    
    return MockWeatherProvider()
