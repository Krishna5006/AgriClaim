"""Tests for configuration and mode switching."""
import pytest


def test_get_mode_status(client, demo_mode):
    """Test getting current mode status."""
    response = client.get("/api/config/mode")
    assert response.status_code == 200
    
    data = response.json()
    assert data["current_mode"] == "demo"
    assert "can_use_live_ai" in data
    assert "can_use_live_speech" in data
    assert "llm_provider" in data
    assert "weather_provider" in data


def test_toggle_mode_to_demo(client, demo_mode):
    """Test toggling to demo mode."""
    response = client.post("/api/config/mode/toggle", json={"mode": "demo"})
    assert response.status_code == 200
    
    data = response.json()
    assert data["current_mode"] == "demo"


def test_toggle_mode_to_live_without_keys(client, demo_mode):
    """Test toggling to live mode without API keys fails."""
    response = client.post("/api/config/mode/toggle", json={"mode": "live"})
    # Should fail because no API keys configured
    assert response.status_code == 400
    assert "api keys" in response.json()["detail"].lower()


def test_list_providers(client):
    """Test listing all available providers."""
    response = client.get("/api/config/providers")
    assert response.status_code == 200
    
    data = response.json()
    assert "ai_providers" in data
    assert "speech_providers" in data
    assert "weather_providers" in data
    
    # Check mock providers are available
    assert data["ai_providers"]["mock"]["available"] is True
    assert data["speech_providers"]["mock"]["available"] is True
    assert data["weather_providers"]["mock"]["available"] is True


def test_provider_status_in_demo_mode(client, demo_mode):
    """Test that mock providers are active in demo mode."""
    response = client.get("/api/config/providers")
    assert response.status_code == 200
    
    data = response.json()
    
    # Mock providers should be active
    assert data["ai_providers"]["mock"]["active"] is True
    assert data["speech_providers"]["mock"]["active"] is True
    
    # Live providers should not be active
    assert data["ai_providers"]["gemini"]["active"] is False
    assert data["speech_providers"]["whisper"]["active"] is False
