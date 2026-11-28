"""Incident schemas for API validation."""
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional
from datetime import datetime


class IncidentBase(BaseModel):
    """Base incident schema with common fields."""
    farmer_name: Optional[str] = Field(None, max_length=200)
    contact: Optional[str] = Field(None, max_length=20)
    state: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    block: Optional[str] = Field(None, max_length=100)
    village: Optional[str] = Field(None, max_length=100)
    crop: Optional[str] = Field(None, max_length=100)
    season: Optional[str] = Field(None, max_length=50)
    incident_type: Optional[str] = Field(None, max_length=100)
    incident_datetime: Optional[datetime] = None
    reported_area: Optional[float] = Field(None, ge=0)
    damage_description: Optional[str] = Field(None, max_length=5000)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    location_accuracy: Optional[float] = Field(None, ge=0)


class IncidentCreate(IncidentBase):
    """Schema for creating a new incident."""
    client_id: Optional[str] = Field(None, max_length=100)


class IncidentUpdate(IncidentBase):
    """Schema for updating an incident."""
    workflow_status: Optional[str] = Field(None, max_length=50)


class IncidentRead(IncidentBase):
    """Schema for reading an incident."""
    id: int
    created_at: datetime
    updated_at: datetime
    workflow_status: str
    client_id: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class IncidentExtractionResult(BaseModel):
    """Schema for AI extraction results."""
    incident_type: Optional[str] = None
    incident_date: Optional[str] = None  # Date string
    incident_time: Optional[str] = None  # Time string
    crop_name: Optional[str] = None
    location: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    village: Optional[str] = None
    affected_area: Optional[float] = None
    damage_description: Optional[str] = None
    missing_fields: list[str] = []
    next_question: Optional[str] = None
    extraction_confidence: Optional[float] = Field(None, ge=0, le=1)
