"""Evidence API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging

from app.core.database import get_db
from app.repositories.incident_repository import IncidentRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.services.evidence_service import EvidenceService
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceRead
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


def get_evidence_service() -> EvidenceService:
    """Dependency to get evidence service."""
    return EvidenceService(
        upload_dir=settings.upload_dir,
        max_size_mb=settings.max_upload_mb
    )


@router.post("/{incident_id}/evidence", response_model=EvidenceRead, status_code=status.HTTP_201_CREATED)
async def upload_evidence(
    incident_id: int,
    file: UploadFile = File(...),
    evidence_type: Optional[str] = Form(None),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    captured_at: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    evidence_service: EvidenceService = Depends(get_evidence_service)
):
    """
    Upload evidence photo for an incident.
    
    Args:
        incident_id: ID of the incident
        file: Image file (JPEG, PNG, WebP)
        evidence_type: Type of evidence (full_field, damage_closeup, another_angle, surroundings)
        latitude: Optional GPS latitude
        longitude: Optional GPS longitude
        captured_at: Optional capture timestamp (ISO format)
    """
    # Verify incident exists
    incident_repo = IncidentRepository(db)
    incident = incident_repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found"
        )
    
    # Read file
    try:
        file_bytes = await file.read()
    except Exception as e:
        logger.error(f"Failed to read uploaded file: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to read uploaded file"
        )
    
    # Validate file
    is_valid, error_message = evidence_service.validate_file(file_bytes, file.content_type)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message
        )
    
    # Validate coordinates if provided
    if latitude is not None and (latitude < -90 or latitude > 90):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid latitude. Must be between -90 and 90"
        )
    
    if longitude is not None and (longitude < -180 or longitude > 180):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid longitude. Must be between -180 and 180"
        )
    
    try:
        # Save file
        storage_filename, sanitized_original = evidence_service.save_evidence(
            incident_id=incident_id,
            file_bytes=file_bytes,
            mime_type=file.content_type,
            original_filename=file.filename
        )
        
        # Generate thumbnail
        evidence_service.generate_thumbnail(incident_id, storage_filename)
        
        # Parse captured_at timestamp
        captured_datetime = None
        if captured_at:
            try:
                captured_datetime = datetime.fromisoformat(captured_at.replace('Z', '+00:00'))
            except ValueError:
                logger.warning(f"Invalid captured_at format: {captured_at}")
        
        # Create database record
        evidence = Evidence(
            incident_id=incident_id,
            storage_filename=storage_filename,
            original_filename_sanitized=sanitized_original,
            mime_type=file.content_type,
            file_size=len(file_bytes),
            evidence_type=evidence_type,
            latitude=latitude,
            longitude=longitude,
            captured_at=captured_datetime,
            metadata_status="unverified"
        )
        
        evidence_repo = EvidenceRepository(db)
        evidence = evidence_repo.create(evidence)
        
        logger.info(f"Evidence uploaded: incident={incident_id}, id={evidence.id}")
        
        return evidence
        
    except Exception as e:
        logger.error(f"Failed to save evidence: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save evidence"
        )


@router.get("/{incident_id}/evidence", response_model=List[EvidenceRead])
async def list_evidence(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Get all evidence for an incident."""
    # Verify incident exists
    incident_repo = IncidentRepository(db)
    incident = incident_repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found"
        )
    
    evidence_repo = EvidenceRepository(db)
    evidence_list = evidence_repo.get_by_incident(incident_id)
    
    return evidence_list


@router.get("/{incident_id}/evidence/{evidence_id}/file")
async def get_evidence_file(
    incident_id: int,
    evidence_id: int,
    db: Session = Depends(get_db),
    evidence_service: EvidenceService = Depends(get_evidence_service)
):
    """Download evidence file."""
    evidence_repo = EvidenceRepository(db)
    evidence = evidence_repo.get_by_id(evidence_id)
    
    if not evidence or evidence.incident_id != incident_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    file_path = evidence_service.get_file_path(incident_id, evidence.storage_filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence file not found on disk"
        )
    
    return FileResponse(
        path=file_path,
        media_type=evidence.mime_type,
        filename=evidence.original_filename_sanitized or evidence.storage_filename
    )


@router.get("/{incident_id}/evidence/{evidence_id}/thumbnail")
async def get_evidence_thumbnail(
    incident_id: int,
    evidence_id: int,
    db: Session = Depends(get_db),
    evidence_service: EvidenceService = Depends(get_evidence_service)
):
    """Get evidence thumbnail."""
    evidence_repo = EvidenceRepository(db)
    evidence = evidence_repo.get_by_id(evidence_id)
    
    if not evidence or evidence.incident_id != incident_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    thumb_path = evidence_service.get_thumbnail_path(incident_id, evidence.storage_filename)
    
    if not thumb_path:
        # Return original file if no thumbnail
        file_path = evidence_service.get_file_path(incident_id, evidence.storage_filename)
        return FileResponse(path=file_path, media_type=evidence.mime_type)
    
    return FileResponse(path=thumb_path, media_type="image/jpeg")


@router.delete("/{incident_id}/evidence/{evidence_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_evidence(
    incident_id: int,
    evidence_id: int,
    db: Session = Depends(get_db),
    evidence_service: EvidenceService = Depends(get_evidence_service)
):
    """Delete evidence."""
    evidence_repo = EvidenceRepository(db)
    evidence = evidence_repo.get_by_id(evidence_id)
    
    if not evidence or evidence.incident_id != incident_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    deleted = evidence_repo.delete(evidence_id, settings.upload_dir)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete evidence"
        )
    
    logger.info(f"Evidence deleted: incident={incident_id}, id={evidence_id}")
    return None


# Need to import os for FileResponse
import os
