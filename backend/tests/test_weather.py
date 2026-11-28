"""Tests for weather API endpoints."""
import pytest
from datetime import datetime, timedelta


def test_get_weather_for_incident(client, sample_incident_data):
    """Test getting weather data for an incident."""
    # Create incident with location and date
    sample_incident_data["incident_datetime"] = datetime.now().isoformat()
    sample_incident_data["latitude"] = 30.0668
    sample_incident_data["longitude"] = 79.0193
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get weather data
    response = client.get(f"/api/incidents/{incident_id}/weather")
    assert response.status_code == 200
    
    data = response.json()
    assert "provider" in data
    assert "data_status" in data
    assert data["incident_id"] == incident_id


def test_get_weather_missing_location(client, sample_incident_data):
    """Test getting weather without location fails."""
    # Create incident without location
    sample_incident_data["latitude"] = None
    sample_incident_data["longitude"] = None
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get weather should fail
    response = client.get(f"/api/incidents/{incident_id}/weather")
    assert response.status_code == 400
    assert "coordinates" in response.json()["detail"].lower()


def test_get_weather_missing_date(client, sample_incident_data):
    """Test getting weather without date fails."""
    # Create incident without date
    sample_incident_data["incident_datetime"] = None
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get weather should fail
    response = client.get(f"/api/incidents/{incident_id}/weather")
    assert response.status_code == 400
    assert "date" in response.json()["detail"].lower()


def test_weather_caching(client, sample_incident_data):
    """Test that weather data is cached."""
    # Create incident with full data
    sample_incident_data["incident_datetime"] = datetime.now().isoformat()
    sample_incident_data["latitude"] = 30.0668
    sample_incident_data["longitude"] = 79.0193
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # First request
    response1 = client.get(f"/api/incidents/{incident_id}/weather")
    assert response1.status_code == 200
    weather_id_1 = response1.json()["id"]
    
    # Second request should return cached data
    response2 = client.get(f"/api/incidents/{incident_id}/weather")
    assert response2.status_code == 200
    weather_id_2 = response2.json()["id"]
    
    # Should be same record
    assert weather_id_1 == weather_id_2


def test_weather_force_refresh(client, sample_incident_data):
    """Test force refreshing weather data."""
    # Create incident
    sample_incident_data["incident_datetime"] = datetime.now().isoformat()
    sample_incident_data["latitude"] = 30.0668
    sample_incident_data["longitude"] = 79.0193
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # First request
    response1 = client.get(f"/api/incidents/{incident_id}/weather")
    assert response1.status_code == 200
    
    # Force refresh
    response2 = client.get(f"/api/incidents/{incident_id}/weather?force_refresh=true")
    assert response2.status_code == 200


def test_get_deadline(client, sample_incident_data):
    """Test getting 72-hour deadline for incident."""
    # Create incident with date
    incident_date = datetime.now() - timedelta(hours=24)
    sample_incident_data["incident_datetime"] = incident_date.isoformat()
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get deadline
    response = client.get(f"/api/incidents/{incident_id}/deadline")
    assert response.status_code == 200
    
    data = response.json()
    assert data["incident_id"] == incident_id
    assert "deadline" in data
    assert "hours_remaining" in data
    assert "status" in data
    assert "message" in data
    
    # Should have ~48 hours remaining
    assert 45 < data["hours_remaining"] < 50


def test_deadline_calculation_overdue(client, sample_incident_data):
    """Test deadline calculation for overdue incident."""
    # Create incident 4 days ago (overdue)
    incident_date = datetime.now() - timedelta(days=4)
    sample_incident_data["incident_datetime"] = incident_date.isoformat()
    
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get deadline
    response = client.get(f"/api/incidents/{incident_id}/deadline")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "overdue"
    assert data["is_overdue"] is True
    assert data["hours_remaining"] < 0
