"""Tests for incident API endpoints."""
import pytest
from datetime import datetime


def test_create_incident(client, sample_incident_data):
    """Test creating a new incident."""
    response = client.post("/api/incidents/", json=sample_incident_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["farmer_name"] == sample_incident_data["farmer_name"]
    assert data["contact"] == sample_incident_data["contact"]
    assert data["incident_type"] == sample_incident_data["incident_type"]
    assert "id" in data
    assert "created_at" in data


def test_create_incident_with_client_id_idempotency(client, sample_incident_data):
    """Test that same client_id returns existing incident."""
    sample_incident_data["client_id"] = "test-client-123"
    
    # First creation
    response1 = client.post("/api/incidents/", json=sample_incident_data)
    assert response1.status_code == 201
    incident_id_1 = response1.json()["id"]
    
    # Second creation with same client_id should return same incident
    response2 = client.post("/api/incidents/", json=sample_incident_data)
    assert response2.status_code == 201
    incident_id_2 = response2.json()["id"]
    
    assert incident_id_1 == incident_id_2


def test_get_incident(client, sample_incident_data):
    """Test retrieving a specific incident."""
    # Create incident first
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Get incident
    response = client.get(f"/api/incidents/{incident_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == incident_id
    assert data["farmer_name"] == sample_incident_data["farmer_name"]


def test_get_nonexistent_incident(client):
    """Test getting an incident that doesn't exist."""
    response = client.get("/api/incidents/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_list_incidents(client, sample_incident_data):
    """Test listing all incidents."""
    # Create multiple incidents
    for i in range(3):
        data = sample_incident_data.copy()
        data["farmer_name"] = f"Farmer {i}"
        client.post("/api/incidents/", json=data)
    
    # List incidents
    response = client.get("/api/incidents/")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3


def test_list_incidents_pagination(client, sample_incident_data):
    """Test incident list pagination."""
    # Create 5 incidents
    for i in range(5):
        data = sample_incident_data.copy()
        data["farmer_name"] = f"Farmer {i}"
        client.post("/api/incidents/", json=data)
    
    # Get first 2
    response = client.get("/api/incidents/?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2
    
    # Get next 2
    response = client.get("/api/incidents/?skip=2&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_update_incident(client, sample_incident_data):
    """Test updating an incident."""
    # Create incident
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Update incident
    update_data = {"damage_description": "Updated damage description"}
    response = client.patch(f"/api/incidents/{incident_id}", json=update_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["damage_description"] == "Updated damage description"
    assert data["farmer_name"] == sample_incident_data["farmer_name"]  # Unchanged


def test_update_nonexistent_incident(client):
    """Test updating an incident that doesn't exist."""
    update_data = {"damage_description": "Updated"}
    response = client.patch("/api/incidents/99999", json=update_data)
    assert response.status_code == 404


def test_delete_incident(client, sample_incident_data):
    """Test deleting an incident."""
    # Create incident
    create_response = client.post("/api/incidents/", json=sample_incident_data)
    incident_id = create_response.json()["id"]
    
    # Delete incident
    response = client.delete(f"/api/incidents/{incident_id}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/api/incidents/{incident_id}")
    assert get_response.status_code == 404


def test_create_incident_missing_optional_fields(client):
    """Test creating incident with only required fields."""
    minimal_data = {
        "farmer_name": "Minimal Farmer",
        "incident_type": "flood"
    }
    
    response = client.post("/api/incidents/", json=minimal_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["farmer_name"] == "Minimal Farmer"
    assert data["incident_type"] == "flood"
