"""Incident repository for database operations."""
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.incident import Incident
from app.schemas.incident import IncidentCreate, IncidentUpdate


class IncidentRepository:
    """Repository for incident database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, incident_data: IncidentCreate) -> Incident:
        """Create a new incident."""
        # Check if client_id already exists (for idempotency)
        if incident_data.client_id:
            existing = self.db.query(Incident).filter(
                Incident.client_id == incident_data.client_id
            ).first()
            if existing:
                return existing
        
        incident = Incident(**incident_data.model_dump(exclude_unset=True))
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)
        return incident
    
    def get_by_id(self, incident_id: int) -> Optional[Incident]:
        """Get incident by ID."""
        return self.db.query(Incident).filter(Incident.id == incident_id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Incident]:
        """Get all incidents with pagination."""
        return self.db.query(Incident).order_by(
            Incident.created_at.desc()
        ).offset(skip).limit(limit).all()
    
    def update(self, incident_id: int, incident_data: IncidentUpdate) -> Optional[Incident]:
        """Update an incident."""
        incident = self.get_by_id(incident_id)
        if not incident:
            return None
        
        update_data = incident_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(incident, key, value)
        
        self.db.commit()
        self.db.refresh(incident)
        return incident
    
    def delete(self, incident_id: int) -> bool:
        """Delete an incident."""
        incident = self.get_by_id(incident_id)
        if not incident:
            return False
        
        self.db.delete(incident)
        self.db.commit()
        return True
