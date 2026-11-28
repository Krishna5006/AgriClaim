"""Base AI provider interface."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.schemas.incident import IncidentExtractionResult


class BaseAIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def extract_incident(
        self,
        transcript: str,
        existing_data: Optional[Dict[str, Any]] = None
    ) -> IncidentExtractionResult:
        """
        Extract incident information from farmer's transcript.
        
        Args:
            transcript: Farmer's spoken statement (transcribed)
            existing_data: Previously extracted incident data
            
        Returns:
            IncidentExtractionResult with extracted fields and next question
        """
        pass
    
    @abstractmethod
    async def generate_followup(
        self,
        incident_data: Dict[str, Any],
        missing_fields: list[str]
    ) -> str:
        """
        Generate a follow-up question for missing information.
        
        Args:
            incident_data: Current incident data
            missing_fields: List of fields that are still missing
            
        Returns:
            Follow-up question in Hindi or English
        """
        pass
