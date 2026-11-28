"""Gemini AI provider for live mode."""
import google.generativeai as genai
from typing import Dict, Any, Optional
import json
import logging
from app.services.ai.base import BaseAIProvider
from app.schemas.incident import IncidentExtractionResult
from app.config import settings

logger = logging.getLogger(__name__)


class GeminiAIProvider(BaseAIProvider):
    """AI provider using Google Gemini for incident extraction."""
    
    def __init__(self):
        """Initialize Gemini with API key."""
        if not settings.gemini_api_key:
            raise ValueError("Gemini API key not configured")
        
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        logger.info("Gemini AI provider initialized")
    
    async def extract_incident(
        self,
        transcript: str,
        existing_data: Optional[Dict[str, Any]] = None
    ) -> IncidentExtractionResult:
        """Extract incident data from transcript using Gemini."""
        
        # Build prompt
        prompt = self._build_extraction_prompt(transcript, existing_data)
        
        try:
            # Call Gemini API
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            logger.info(f"Gemini response received: {len(response_text)} chars")
            
            # Parse JSON response
            # Remove markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response_text)
            
            # Build result
            result = IncidentExtractionResult(
                incident_type=data.get("incident_type"),
                crop_name=data.get("crop_name"),
                district=data.get("district"),
                state=data.get("state"),
                location=data.get("location"),
                incident_date=data.get("incident_date"),
                damage_description=data.get("damage_description"),
                affected_area=data.get("affected_area"),
                missing_fields=data.get("missing_fields", []),
                next_question=data.get("next_question"),
                extraction_confidence=data.get("confidence", 0.7)
            )
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            logger.error(f"Response text: {response_text}")
            # Fallback to empty result
            return IncidentExtractionResult(
                missing_fields=["incident_type", "crop_name", "location", "incident_date"],
                next_question="कृपया अपनी फसल की क्षति के बारे में फिर से बताएं। (Please tell us again about your crop damage.)"
            )
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise
    
    async def generate_followup(
        self,
        incident_data: Dict[str, Any],
        missing_fields: list[str]
    ) -> str:
        """Generate follow-up question using Gemini."""
        
        prompt = f"""You are a helpful assistant for Indian farmers filing crop insurance claims.

Current incident data:
{json.dumps(incident_data, indent=2)}

Missing fields: {', '.join(missing_fields)}

Generate a natural follow-up question in Hindi (with English translation) asking for the first missing field.
Keep it simple, conversational, and empathetic.

Return ONLY the question text, nothing else."""

        try:
            response = self.model.generate_content(prompt)
            question = response.text.strip()
            logger.info(f"Generated follow-up question: {question[:100]}")
            return question
        except Exception as e:
            logger.error(f"Error generating follow-up: {e}")
            # Fallback question
            return "कृपया अधिक जानकारी दें। (Please provide more information.)"
    
    def _build_extraction_prompt(
        self,
        transcript: str,
        existing_data: Optional[Dict[str, Any]]
    ) -> str:
        """Build the extraction prompt for Gemini."""
        
        prompt = f"""You are an AI assistant helping Indian farmers file crop insurance claims under PMFBY (Pradhan Mantri Fasal Bima Yojana).

Extract incident information from the farmer's statement. The statement may be in Hindi, English, or Hinglish (mix).

Farmer's statement:
"{transcript}"
"""

        if existing_data:
            prompt += f"""

Previously extracted data:
{json.dumps(existing_data, indent=2)}

Update or supplement this data with new information from the current statement.
"""

        prompt += """

Extract the following fields if mentioned:
- incident_type: Type of damage (hailstorm, heavy_rainfall, drought, pest_attack, disease, storm, flood, etc.)
- crop_name: Name of the crop (wheat, rice/paddy, mustard, maize, cotton, sugarcane, etc.)
- district: District name
- state: State name (default to Uttarakhand if not mentioned but district suggests it)
- location: Village or locality name
- incident_date: When the damage occurred (use relative dates like "yesterday", "2 days ago", "today")
- damage_description: Brief description of the damage in the farmer's words
- affected_area: Area affected in acres/hectares if mentioned

Also determine:
- missing_fields: Array of field names that are still missing or unclear
- next_question: A natural follow-up question in Hindi (with English translation in parentheses) asking for the MOST IMPORTANT missing field
- confidence: Your confidence in the extraction (0.0 to 1.0)

IMPORTANT:
- If a field is not mentioned, leave it null and add it to missing_fields
- For incident_date, use relative terms like "today", "yesterday", "2_days_ago" rather than specific dates
- The next_question should be in Hindi with English translation in parentheses
- Be lenient with spelling variations and transliterations
- Common Hindi words: kal=yesterday, aaj=today, parso=day before yesterday, ole=hail, baarish=rain, fasal=crop, nuksaan=damage

Return ONLY valid JSON with this exact structure:
{
  "incident_type": "string or null",
  "crop_name": "string or null",
  "district": "string or null",
  "state": "string or null",
  "location": "string or null",
  "incident_date": "string or null",
  "damage_description": "string or null",
  "affected_area": "string or null",
  "missing_fields": ["field1", "field2"],
  "next_question": "question in Hindi (English translation)",
  "confidence": 0.85
}

Do NOT include any explanatory text, only the JSON object."""

        return prompt

