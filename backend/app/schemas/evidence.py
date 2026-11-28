"""Evidence schemas for API validation."""
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime


class EvidenceBase(BaseModel):
    """Base evidence schema."""
    evidence_type: Optional[str] = Field(None, max_length=100)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    captured_at: Optional[datetime] = None


class EvidenceCreate(EvidenceBase):
    """Schema for creating evidence (file upload handled separately)."""
    pass


class EvidenceRead(EvidenceBase):
    """Schema for reading evidence."""
    id: int
    incident_id: int
    storage_filename: str
    original_filename_sanitized: Optional[str] = None
    mime_type: str
    file_size: int
    uploaded_at: datetime
    metadata_status: str
    
    model_config = ConfigDict(from_attributes=True)
