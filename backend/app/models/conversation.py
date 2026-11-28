"""Conversation database model."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from app.core.database import Base


class Conversation(Base):
    """Conversation model for voice interaction history."""
    
    __tablename__ = "conversations"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to incident
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Conversation details
    speaker = Column(String(50), nullable=False)  # farmer, ai, system
    transcript = Column(Text)
    language = Column(String(20))  # hi, en, etc.
    
    # Metadata
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    interaction_mode = Column(String(50), default="demo")  # demo, live
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, incident_id={self.incident_id}, speaker={self.speaker})>"
