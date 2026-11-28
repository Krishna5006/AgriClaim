"""Conversation and transcription API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.core.database import get_db
from app.repositories.incident_repository import IncidentRepository
from app.config import get_ai_provider, get_speech_provider
from app.services.ai.base import BaseAIProvider
from app.services.speech.base import BaseSpeechProvider
from app.models.conversation import Conversation
from pydantic import BaseModel

router = APIRouter()
logger = logging.getLogger(__name__)


class ConversationRequest(BaseModel):
    """Request to process a conversation turn."""
    transcript: str
    language: Optional[str] = "hi"


class ConversationResponse(BaseModel):
    """Response from conversation processing."""
    incident_id: int
    extraction_result: dict
    next_question: Optional[str] = None
    conversation_id: int


@router.post("/{incident_id}/transcribe")
async def transcribe_audio(
    incident_id: int,
    file: UploadFile = File(...),
    language: Optional[str] = Form("hi"),
    db: Session = Depends(get_db),
    speech_provider: BaseSpeechProvider = Depends(get_speech_provider)
):
    """
    Transcribe audio file for an incident.
    
    Args:
        incident_id: ID of the incident
        file: Audio file (webm, mp4, wav, ogg)
        language: Preferred language (hi, en)
    """
    # Verify incident exists
    repo = IncidentRepository(db)
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found"
        )
    
    # Validate file type
    allowed_mimes = ["audio/webm", "audio/mp4", "audio/wav", "audio/ogg", "audio/mpeg"]
    if file.content_type not in allowed_mimes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid audio type. Allowed: {', '.join(allowed_mimes)}"
        )
    
    # Validate file size (10MB max)
    audio_bytes = await file.read()
    max_size = 10 * 1024 * 1024  # 10MB
    if len(audio_bytes) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {max_size / 1024 / 1024}MB"
        )
    
    try:
        # Transcribe
        result = await speech_provider.transcribe(
            audio_bytes=audio_bytes,
            mime_type=file.content_type,
            language=language
        )
        
        # Save conversation record
        conversation = Conversation(
            incident_id=incident_id,
            speaker="farmer",
            transcript=result.transcript,
            language=result.language,
            interaction_mode="demo" if result.is_demo else "live"
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        logger.info(f"Transcribed audio for incident {incident_id}")
        
        return {
            "transcript": result.transcript,
            "language": result.language,
            "confidence": result.confidence,
            "provider": result.provider,
            "is_demo": result.is_demo,
            "conversation_id": conversation.id
        }
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transcription failed"
        )


@router.post("/{incident_id}/conversation", response_model=ConversationResponse)
async def process_conversation(
    incident_id: int,
    request: ConversationRequest,
    db: Session = Depends(get_db),
    ai_provider: BaseAIProvider = Depends(get_ai_provider)
):
    """
    Process a conversation turn - extract incident data from transcript.
    
    Args:
        incident_id: ID of the incident
        request: Conversation request with transcript
    """
    # Verify incident exists
    repo = IncidentRepository(db)
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found"
        )
    
    try:
        # Get existing incident data
        existing_data = {
            "incident_type": incident.incident_type,
            "crop": incident.crop,
            "district": incident.district,
            "state": incident.state,
            "village": incident.village,
            "incident_datetime": str(incident.incident_datetime) if incident.incident_datetime else None,
            "damage_description": incident.damage_description
        }
        
        # Extract information from transcript
        extraction = await ai_provider.extract_incident(
            transcript=request.transcript,
            existing_data=existing_data
        )
        
        # Update incident with extracted data
        update_data = {}
        if extraction.incident_type:
            update_data["incident_type"] = extraction.incident_type
        if extraction.crop_name:
            update_data["crop"] = extraction.crop_name
        if extraction.district:
            update_data["district"] = extraction.district
        if extraction.state:
            update_data["state"] = extraction.state
        if extraction.village:
            update_data["village"] = extraction.village
        if extraction.damage_description:
            update_data["damage_description"] = extraction.damage_description
        
        # Update incident
        for key, value in update_data.items():
            setattr(incident, key, value)
        
        db.commit()
        db.refresh(incident)
        
        # Save AI response as conversation
        if extraction.next_question:
            ai_conversation = Conversation(
                incident_id=incident_id,
                speaker="ai",
                transcript=extraction.next_question,
                language=request.language,
                interaction_mode="demo"  # Will be updated when live AI is integrated
            )
            db.add(ai_conversation)
            db.commit()
            db.refresh(ai_conversation)
            conversation_id = ai_conversation.id
        else:
            conversation_id = 0
        
        logger.info(f"Processed conversation for incident {incident_id}")
        
        return ConversationResponse(
            incident_id=incident_id,
            extraction_result=extraction.model_dump(),
            next_question=extraction.next_question,
            conversation_id=conversation_id
        )
        
    except Exception as e:
        logger.error(f"Conversation processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process conversation"
        )
