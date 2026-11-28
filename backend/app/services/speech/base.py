"""Base speech provider interface."""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Optional


class TranscriptionResult(BaseModel):
    """Result of speech transcription."""
    transcript: str
    language: Optional[str] = None
    confidence: Optional[float] = None
    duration: Optional[float] = None
    provider: str
    is_demo: bool = False


class BaseSpeechProvider(ABC):
    """Abstract base class for speech-to-text providers."""
    
    @abstractmethod
    async def transcribe(
        self,
        audio_bytes: bytes,
        mime_type: str,
        language: Optional[str] = None
    ) -> TranscriptionResult:
        """
        Transcribe audio to text.
        
        Args:
            audio_bytes: Audio file content
            mime_type: MIME type of audio file
            language: Preferred language (e.g., 'hi' for Hindi, 'en' for English)
            
        Returns:
            TranscriptionResult with transcript and metadata
        """
        pass
