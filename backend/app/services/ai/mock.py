"""Mock AI provider for demo mode."""
import re
from typing import Dict, Any, Optional
from app.services.ai.base import BaseAIProvider
from app.schemas.incident import IncidentExtractionResult


class MockAIProvider(BaseAIProvider):
    """Mock AI provider that returns deterministic demo responses."""
    
    async def extract_incident(
        self,
        transcript: str,
        existing_data: Optional[Dict[str, Any]] = None
    ) -> IncidentExtractionResult:
        """Extract incident data from transcript using pattern matching."""
        
        transcript_lower = transcript.lower()
        result = IncidentExtractionResult()
        
        # Detect incident type
        if any(word in transcript_lower for word in ["ole", "hail", "baraf"]):
            result.incident_type = "hailstorm"
        elif any(word in transcript_lower for word in ["baarish", "rain", "flood", "baadh"]):
            result.incident_type = "heavy_rainfall"
        elif any(word in transcript_lower for word in ["sukha", "drought", "pani nahi"]):
            result.incident_type = "drought"
        elif any(word in transcript_lower for word in ["tufan", "storm", "aandhi"]):
            result.incident_type = "storm"
        
        # Detect crop
        crops = {
            "sarson": "mustard", "gehun": "wheat", "dhan": "paddy",
            "makka": "maize", "bajra": "millet", "mustard": "mustard",
            "wheat": "wheat", "paddy": "paddy", "rice": "paddy"
        }
        for crop_hi, crop_en in crops.items():
            if crop_hi in transcript_lower:
                result.crop_name = crop_en
                break
        
        # Detect location
        districts = ["chamoli", "dehradun", "haridwar", "nainital", "almora", "pauri"]
        for district in districts:
            if district in transcript_lower:
                result.district = district.title()
                result.location = f"{district.title()} District"
                break
        
        states = ["uttarakhand", "punjab", "haryana", "uttar pradesh", "madhya pradesh"]
        for state in states:
            if state in transcript_lower:
                result.state = state.title()
                break
        
        # Detect date references
        if any(word in transcript_lower for word in ["kal", "yesterday", "last night"]):
            result.incident_date = "yesterday"
        elif any(word in transcript_lower for word in ["parso", "day before"]):
            result.incident_date = "day_before_yesterday"
        elif any(word in transcript_lower for word in ["aaj", "today"]):
            result.incident_date = "today"
        
        # Extract damage description
        result.damage_description = transcript[:500]  # First 500 chars
        
        # Determine missing fields
        missing = []
        if not result.incident_type:
            missing.append("incident_type")
        if not result.crop_name:
            missing.append("crop")
        if not result.incident_date:
            missing.append("incident_date")
        if not result.district and not result.location:
            missing.append("location")
        
        result.missing_fields = missing
        
        # Generate next question
        if missing:
            result.next_question = await self.generate_followup({}, missing)
        
        # Confidence (mock)
        result.extraction_confidence = 0.85 if len(missing) < 3 else 0.65
        
        return result
    
    async def generate_followup(
        self,
        incident_data: Dict[str, Any],
        missing_fields: list[str]
    ) -> str:
        """Generate follow-up question for missing fields."""
        
        questions = {
            "incident_type": "Aapki fasal ko kis prakar ka nuksaan hua? (What type of damage occurred?)",
            "crop": "Kaun si fasal ko nuksaan hua hai? (Which crop was damaged?)",
            "incident_date": "Yeh nuksaan kis din hua tha? (When did this damage occur?)",
            "location": "Aapka khet kis gaon ya zile mein hai? (In which village or district is your field?)",
            "affected_area": "Kitne area mein nuksaan hua hai? (How much area was affected?)",
            "incident_time": "Nuksaan kis samay hua tha? (At what time did the damage occur?)"
        }
        
        # Return question for first missing field
        if missing_fields:
            field = missing_fields[0]
            return questions.get(field, "Kya aap aur jaankari de sakte hain? (Can you provide more information?)")
        
        return "Dhanyavaad. Kya koi aur jaankari hai? (Thank you. Is there any other information?)"
