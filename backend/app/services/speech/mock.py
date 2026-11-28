"""Mock speech provider for demo mode."""
from typing import Optional
from app.services.speech.base import BaseSpeechProvider, TranscriptionResult


class MockSpeechProvider(BaseSpeechProvider):
    """Mock speech provider that returns demo transcripts."""
    
    # Demo scenario transcripts
    DEMO_TRANSCRIPTS = [
        "Kal raat mere khet mein bahut tez baarish aur ole pade. Meri sarson ki fasal gir gayi hai. Khet Chamoli district mein hai.",
        "Meri gehun ki fasal ko bahut nuksaan hua hai. Pichhle hafte aandhi aayi thi.",
        "Mere khet mein sukha pad gaya hai. Teen mahine se pani nahi aaya. Dhan ki fasal barbaad ho gayi.",
        "Kal subah tufan aaya aur meri makka ki fasal ko bahut nuksaan hua. Lagbhag 2 acre area affected hai.",
        "Baarish ke baad mere khet mein paani bhar gaya hai. Gehun ki fasal doob gayi hai."
    ]
    
    def __init__(self):
        self.call_count = 0
    
    async def transcribe(
        self,
        audio_bytes: bytes,
        mime_type: str,
        language: Optional[str] = None
    ) -> TranscriptionResult:
        """Return deterministic demo transcript."""
        
        # Cycle through demo transcripts
        transcript = self.DEMO_TRANSCRIPTS[self.call_count % len(self.DEMO_TRANSCRIPTS)]
        self.call_count += 1
        
        return TranscriptionResult(
            transcript=transcript,
            language=language or "hi",
            confidence=0.95,
            duration=len(audio_bytes) / 16000.0,  # Mock duration
            provider="mock",
            is_demo=True
        )
