"""Tests for health check endpoints."""
import pytest


def test_health_check(client):
    """Test basic health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "mode" in data
    assert "app_env" in data


def test_config_status(client):
    """Test configuration status endpoint."""
    response = client.get("/api/config/status")
    assert response.status_code == 200
    data = response.json()
    assert "mode" in data
    assert "live_ai_available" in data


def test_health_check_has_security_headers(client):
    """Test that security headers are present."""
    response = client.get("/api/health")
    assert response.status_code == 200
    
    # Check security headers
    assert "x-content-type-options" in response.headers
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "x-frame-options" in response.headers
    assert response.headers["x-frame-options"] == "DENY"
    assert "content-security-policy" in response.headers


def test_detailed_health(client):
    """Test detailed health check endpoint."""
    response = client.get("/api/config/health/detailed")
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert "mode" in data
    assert "providers" in data
    assert "database" in data
    assert "uploads" in data
    
    # Check provider info
    assert "llm" in data["providers"]
    assert "speech" in data["providers"]
    assert "weather" in data["providers"]
