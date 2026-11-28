"""Evidence database model."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, BigInteger
from sqlalchemy.sql import func
from app.core.database import Base


class Evidence(Base):
    """Evidence model for photos and other documentation."""
    
    __tablename__ = "evidence"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to incident
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # File information
    storage_filename = Column(String(255), nullable=False, unique=True)  # Server-generated UUID filename
    original_filename_sanitized = Column(String(255))  # Sanitized original name for display
    mime_type = Column(String(100), nullable=False)
    file_size = Column(BigInteger, nullable=False)  # in bytes
    
    # Evidence metadata
    evidence_type = Column(String(100))  # full_field, damage_closeup, another_angle, surroundings
    captured_at = Column(DateTime(timezone=True))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Optional location data
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Metadata verification status
    metadata_status = Column(String(50), default="unverified")  # unverified, verified, suspicious
    
    def __repr__(self):
        return f"<Evidence(id={self.id}, incident_id={self.incident_id}, type={self.evidence_type})>"
