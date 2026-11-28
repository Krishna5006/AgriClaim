"""Conversation schemas for API validation."""
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class ConversationRead(BaseModel):
    """Schema for reading conversation history."""
    id: int
    incident_id: int
    speaker: str
    transcript: Optional[str] = None
    language: Optional[str] = None
    timestamp: datetime
    interaction_mode: str
    
    model_config = ConfigDict(from_attributes=True)
