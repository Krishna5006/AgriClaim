"""Incident database model."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base


class Incident(Base):
    """Incident model representing a crop loss report."""
    
    __tablename__ = "incidents"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Farmer information
    farmer_name = Column(String(200))
    contact = Column(String(20))
    
    # Location information
    state = Column(String(100))
    district = Column(String(100))
    block = Column(String(100))
    village = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    location_accuracy = Column(Float)  # in meters
    
    # Crop information
    crop = Column(String(100))
    season = Column(String(50))
    
    # Incident details
    incident_type = Column(String(100))  # hailstorm, flood, drought, etc.
    incident_datetime = Column(DateTime(timezone=True))
    reported_area = Column(Float)  # in acres or hectares
    damage_description = Column(Text)
    
    # Workflow status
    workflow_status = Column(
        String(50), 
        default="draft"
    )  # draft, collecting_evidence, ready, report_generated, submitted
    
    # Client-side unique identifier for offline sync
    client_id = Column(String(100), unique=True, index=True)
    
    def __repr__(self):
        return f"<Incident(id={self.id}, crop={self.crop}, type={self.incident_type})>"
