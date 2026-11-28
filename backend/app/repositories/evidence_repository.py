"""Evidence repository for database operations."""
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.evidence import Evidence
import os


class EvidenceRepository:
    """Repository for evidence database operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, evidence: Evidence) -> Evidence:
        """Create a new evidence record."""
        self.db.add(evidence)
        self.db.commit()
        self.db.refresh(evidence)
        return evidence
    
    def get_by_id(self, evidence_id: int) -> Optional[Evidence]:
        """Get evidence by ID."""
        return self.db.query(Evidence).filter(Evidence.id == evidence_id).first()
    
    def get_by_incident(self, incident_id: int) -> List[Evidence]:
        """Get all evidence for an incident."""
        return self.db.query(Evidence).filter(
            Evidence.incident_id == incident_id
        ).order_by(Evidence.uploaded_at.desc()).all()
    
    def delete(self, evidence_id: int, upload_dir: str) -> bool:
        """Delete an evidence record and its file."""
        evidence = self.get_by_id(evidence_id)
        if not evidence:
            return False
        
        # Delete file from disk
        file_path = os.path.join(upload_dir, str(evidence.incident_id), evidence.storage_filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Failed to delete file: {e}")
        
        # Delete thumbnail if exists
        thumb_path = os.path.join(upload_dir, str(evidence.incident_id), "thumbs", evidence.storage_filename)
        if os.path.exists(thumb_path):
            try:
                os.remove(thumb_path)
            except Exception as e:
                print(f"Failed to delete thumbnail: {e}")
        
        # Delete database record
        self.db.delete(evidence)
        self.db.commit()
        return True
    
    def count_by_incident(self, incident_id: int) -> int:
        """Count evidence items for an incident."""
        return self.db.query(Evidence).filter(
            Evidence.incident_id == incident_id
        ).count()
