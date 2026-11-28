"""Tests for AI, Speech, and Weather providers."""
import pytest
from app.services.ai.mock import MockAIProvider
from app.services.speech.mock import MockSpeechProvider
from app.services.weather.mock import MockWeatherProvider


class TestMockAIProvider:
    """Tests for MockAIProvider."""
    
    @pytest.mark.asyncio
    async def test_extract_incident_hailstorm(self):
        """Test extracting hailstorm incident."""
        provider = MockAIProvider()
        transcript = "Mere khet mein kal ole pade aur sarson ki fasal ko nuksaan hua"
        
        result = await provider.extract_incident(transcript)
        
        assert result.incident_type == "hailstorm"
        assert result.crop_name == "mustard"
        assert result.incident_date in ["yesterday", "kal"]
    
    @pytest.mark.asyncio
    async def test_extract_incident_multiple_crops(self):
        """Test that the provider detects crops correctly."""
        provider = MockAIProvider()
        
        crops_to_test = {
            "gehun": "wheat",
            "dhan": "paddy",
            "makka": "maize",
            "sarson": "mustard"
        }
        
        for hindi_crop, english_crop in crops_to_test.items():
            transcript = f"Mere khet mein {hindi_crop} ki fasal ko nuksaan hua"
            result = await provider.extract_incident(transcript)
            assert result.crop_name == english_crop
    
    @pytest.mark.asyncio
    async def test_extract_incident_location(self):
        """Test location extraction."""
        provider = MockAIProvider()
        transcript = "Chamoli district mein mere khet ko nuksaan hua"
        
        result = await provider.extract_incident(transcript)
        
        assert result.district == "Chamoli"
        assert "Chamoli" in result.location
    
    @pytest.mark.asyncio
    async def test_missing_fields_detection(self):
        """Test that missing fields are detected."""
        provider = MockAIProvider()
        transcript = "Mere khet ko nuksaan hua"  # Very vague
        
        result = await provider.extract_incident(transcript)
        
        assert len(result.missing_fields) > 0
        assert result.next_question is not None
    
    @pytest.mark.asyncio
    async def test_generate_followup(self):
        """Test follow-up question generation."""
        provider = MockAIProvider()
        
        incident_data = {}
        missing_fields = ["incident_type"]
        
        question = await provider.generate_followup(incident_data, missing_fields)
        
        assert question is not None
        assert len(question) > 0


class TestMockSpeechProvider:
    """Tests for MockSpeechProvider."""
    
    @pytest.mark.asyncio
    async def test_transcribe_returns_demo_transcript(self):
        """Test that transcription returns a demo transcript."""
        provider = MockSpeechProvider()
        
        # Mock audio bytes
        audio_bytes = b"fake audio data"
        mime_type = "audio/webm"
        
        result = await provider.transcribe(audio_bytes, mime_type)
        
        assert result.provider == "mock"
        assert result.is_demo is True
        assert len(result.transcript) > 0
    
    @pytest.mark.asyncio
    async def test_transcribe_different_scenarios(self):
        """Test that different calls return different transcripts."""
        provider = MockSpeechProvider()
        
        transcripts = set()
        for _ in range(5):
            audio_bytes = b"fake audio data"
            result = await provider.transcribe(audio_bytes, "audio/webm")
            transcripts.add(result.transcript)
        
        # Should have multiple different transcripts
        assert len(transcripts) > 1


class TestMockWeatherProvider:
    """Tests for MockWeatherProvider."""
    
    @pytest.mark.asyncio
    async def test_get_weather_returns_simulated_data(self):
        """Test that weather provider returns simulated data."""
        provider = MockWeatherProvider()
        
        result = await provider.get_weather(
            latitude=30.0668,
            longitude=79.0193,
            date="2026-11-28"
        )
        
        assert result.provider == "mock"
        assert result.is_simulated is True
        assert result.data_status == "DEMO_DATA"  # Mock provider uses uppercase
    
    @pytest.mark.asyncio
    async def test_get_weather_has_expected_fields(self):
        """Test that weather data has all expected fields."""
        provider = MockWeatherProvider()
        
        result = await provider.get_weather(
            latitude=30.0668,
            longitude=79.0193,
            date="2026-11-28"
        )
        
        assert result.rainfall_mm is not None
        assert result.temperature_max_c is not None
        assert result.temperature_min_c is not None
        assert result.temperature_mean_c is not None
        assert result.wind_speed_kmh is not None
    
    @pytest.mark.asyncio
    async def test_get_weather_reasonable_values(self):
        """Test that weather values are within reasonable ranges."""
        provider = MockWeatherProvider()
        
        result = await provider.get_weather(
            latitude=30.0668,
            longitude=79.0193,
            date="2026-11-28"
        )
        
        # Temperature should be reasonable for India
        assert -10 < result.temperature_min_c < 50
        assert -10 < result.temperature_max_c < 50
        assert result.temperature_min_c < result.temperature_max_c
        
        # Rainfall should be non-negative
        assert result.rainfall_mm >= 0
        
        # Wind speed should be non-negative
        assert result.wind_speed_kmh >= 0
