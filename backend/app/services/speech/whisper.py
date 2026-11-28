"""Whisper speech provider for live mode."""
from openai import AsyncOpenAI
from typing import Optional
import io
import logging
from app.services.speech.base import BaseSpeechProvider, TranscriptionResult
from app.config import settings

logger = logging.getLogger(__name__)


class WhisperSpeechProvider(BaseSpeechProvider):
    """Speech provider using OpenAI Whisper for transcription."""
    
    def __init__(self):
        """Initialize Whisper with OpenAI API key."""
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        logger.info("Whisper speech provider initialized")
    
    async def transcribe(
        self,
        audio_bytes: bytes,
        mime_type: str,
        language: Optional[str] = None
    ) -> TranscriptionResult:
        """Transcribe audio using OpenAI Whisper API."""
        
        try:
            # Determine file extension from MIME type
            ext = self._get_extension(mime_type)
            
            # Create a file-like object
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = f"audio.{ext}"
            
            # Build request parameters
            params = {
                "model": "whisper-1",
                "file": audio_file,
            }
            
            # Add language if specified
            if language:
                # Whisper uses ISO 639-1 codes (hi, en, etc.)
                params["language"] = language
            
            logger.info(f"Transcribing {len(audio_bytes)} bytes of {mime_type} audio")
            
            # Call Whisper API
            response = await self.client.audio.transcriptions.create(**params)
            
            transcript = response.text.strip()
            
            logger.info(f"Transcription successful: {len(transcript)} chars")
            logger.debug(f"Transcript preview: {transcript[:100]}")
            
            # Build result
            result = TranscriptionResult(
                transcript=transcript,
                language=language or "auto",
                confidence=None,  # Whisper doesn't provide confidence scores
                duration=None,  # We don't have duration from bytes alone
                provider="whisper",
                is_demo=False
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Whisper API error: {e}")
            raise ValueError(f"Transcription failed: {str(e)}")
    
    def _get_extension(self, mime_type: str) -> str:
        """Get file extension from MIME type."""
        mime_to_ext = {
            "audio/wav": "wav",
            "audio/wave": "wav",
            "audio/x-wav": "wav",
            "audio/mp3": "mp3",
            "audio/mpeg": "mp3",
            "audio/mp4": "mp4",
            "audio/m4a": "m4a",
            "audio/x-m4a": "m4a",
            "audio/webm": "webm",
            "audio/ogg": "ogg",
            "audio/flac": "flac",
        }
        
        ext = mime_to_ext.get(mime_type.lower())
        if not ext:
            logger.warning(f"Unknown MIME type {mime_type}, defaulting to mp3")
            ext = "mp3"
        
        return ext


class WhisperSpeechProviderWithLanguageDetection(WhisperSpeechProvider):
    """
    Extended Whisper provider that attempts language detection.
    
    This variant makes two API calls:
    1. First transcription to detect language
    2. Second transcription with detected language for better accuracy
    
    Use only when language detection is critical and API cost is acceptable.
    """
    
    async def transcribe(
        self,
        audio_bytes: bytes,
        mime_type: str,
        language: Optional[str] = None
    ) -> TranscriptionResult:
        """Transcribe with automatic language detection."""
        
        # If language is already specified, use parent implementation
        if language:
            return await super().transcribe(audio_bytes, mime_type, language)
        
        try:
            # First pass: detect language
            ext = self._get_extension(mime_type)
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = f"audio.{ext}"
            
            logger.info("First pass: detecting language")
            
            response = await self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json"  # Includes language info
            )
            
            detected_language = getattr(response, 'language', None)
            transcript = response.text.strip()
            
            if detected_language:
                logger.info(f"Detected language: {detected_language}")
                
                # Second pass: transcribe with detected language for better accuracy
                audio_file = io.BytesIO(audio_bytes)
                audio_file.name = f"audio.{ext}"
                
                logger.info(f"Second pass: transcribing with language={detected_language}")
                
                response = await self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=detected_language
                )
                
                transcript = response.text.strip()
            
            result = TranscriptionResult(
                transcript=transcript,
                language=detected_language or "unknown",
                confidence=None,
                duration=None,
                provider="whisper_with_detection",
                is_demo=False
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Whisper language detection error: {e}")
            # Fallback to basic transcription
            return await super().transcribe(audio_bytes, mime_type, None)

