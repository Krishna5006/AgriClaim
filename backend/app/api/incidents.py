"""Incident API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.repositories.incident_repository import IncidentRepository
from app.schemas.incident import IncidentCreate, IncidentUpdate, IncidentRead

router = APIRouter()


def get_incident_repo(db: Session = Depends(get_db)) -> IncidentRepository:
    """Dependency to get incident repository."""
    return IncidentRepository(db)


@router.post("/", response_model=IncidentRead, status_code=status.HTTP_201_CREATED)
async def create_incident(
    incident: IncidentCreate,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """
    Create a new incident.
    
    Supports idempotency via client_id - if the same client_id is provided,
    returns the existing incident instead of creating a duplicate.
    """
    try:
        new_incident = repo.create(incident)
        return new_incident
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create incident"
        )


@router.get("/", response_model=List[IncidentRead])
async def list_incidents(
    skip: int = 0,
    limit: int = 100,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """
    List all incidents with pagination.
    
    Args:
        skip: Number of records to skip (default: 0)
        limit: Maximum number of records to return (default: 100, max: 100)
    """
    if limit > 100:
        limit = 100
    
    incidents = repo.get_all(skip=skip, limit=limit)
    return incidents


@router.get("/{incident_id}", response_model=IncidentRead)
async def get_incident(
    incident_id: int,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """Get a specific incident by ID."""
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    return incident


@router.patch("/{incident_id}", response_model=IncidentRead)
async def update_incident(
    incident_id: int,
    incident_update: IncidentUpdate,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """
    Update an incident.
    
    Only provided fields will be updated. Omitted fields remain unchanged.
    """
    incident = repo.update(incident_id, incident_update)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    return incident


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_incident(
    incident_id: int,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """Delete an incident and all associated data."""
    deleted = repo.delete(incident_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    return None
