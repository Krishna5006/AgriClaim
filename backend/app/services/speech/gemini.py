"""
Gemini Speech Provider for voice transcription.

Uses Google's Gemini API for audio transcription.
Cost-effective alternative to OpenAI's Whisper.
"""

import io
import base64
from typing import Optional
import google.generativeai as genai

from .base import BaseSpeechProvider, TranscriptionResult


class GeminiSpeechProvider(BaseSpeechProvider):
    """Speech provider using Google Gemini for transcription."""

    def __init__(self):
        """Initialize the Gemini speech provider."""
        from app.core.config import settings
        
        self.api_key = settings.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not configured")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        mime_type: str = "audio/webm"
    ) -> TranscriptionResult:
        """
        Transcribe audio using Gemini's multimodal capabilities.
        
        Args:
            audio_data: Raw audio bytes
            language: Target language (e.g., 'en', 'hi')
            mime_type: MIME type of the audio
            
        Returns:
            TranscriptionResult with text and metadata
        """
        try:
            # Prepare language instruction
            lang_instruction = ""
            if language:
                lang_map = {
                    'en': 'English',
                    'hi': 'Hindi',
                    'mr': 'Marathi',
                    'gu': 'Gujarati',
                    'te': 'Telugu',
                    'ta': 'Tamil',
                    'kn': 'Kannada',
                    'bn': 'Bengali',
                }
                lang_name = lang_map.get(language, language)
                lang_instruction = f" in {lang_name}"
            
            # Create prompt for transcription
            prompt = f"""Please transcribe the following audio recording{lang_instruction}.
            
Provide only the transcribed text, nothing else. If the audio contains a conversation about crop damage or insurance, 
transcribe it accurately including:
- Farmer's name and contact
- Location details
- Crop type and area
- Type of damage/loss
- Date of incident
- Any other relevant details

Transcription:"""
            
            # Prepare audio for Gemini
            # Gemini accepts audio inline data
            audio_part = {
                "mime_type": mime_type,
                "data": base64.b64encode(audio_data).decode('utf-8')
            }
            
            # Generate transcription
            response = self.model.generate_content([
                prompt,
                audio_part
            ])
            
            # Extract text
            transcribed_text = response.text.strip()
            
            # Detect if it's empty or error
            if not transcribed_text:
                return TranscriptionResult(
                    text="[Unable to transcribe audio]",
                    language=language or "unknown",
                    confidence=0.0,
                    duration=None
                )
            
            return TranscriptionResult(
                text=transcribed_text,
                language=language or "auto-detected",
                confidence=0.9,  # Gemini doesn't provide confidence scores
                duration=None  # Duration not available from Gemini
            )
            
        except Exception as e:
            # Log error and return error result
            import logging
            logging.error(f"Gemini transcription error: {str(e)}")
            
            return TranscriptionResult(
                text=f"[Transcription error: {str(e)}]",
                language=language or "unknown",
                confidence=0.0,
                duration=None
            )


class GeminiSpeechProviderWithFallback(GeminiSpeechProvider):
    """
    Gemini Speech Provider with fallback to mock for development.
    
    Useful for testing when API quota is limited.
    """
    
    def __init__(self):
        """Initialize with optional fallback."""
        try:
            super().__init__()
            self.has_api_key = True
        except ValueError:
            # No API key - will use mock fallback
            self.has_api_key = False
            from .mock import MockSpeechProvider
            self.fallback = MockSpeechProvider()
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        mime_type: str = "audio/webm"
    ) -> TranscriptionResult:
        """Transcribe with fallback to mock if no API key."""
        if not self.has_api_key:
            return await self.fallback.transcribe(audio_data, language, mime_type)
        
        return await super().transcribe(audio_data, language, mime_type)
