"""Demo scenario endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.incident import Incident
from app.models.conversation import Conversation
from app.schemas.incident import IncidentRead

router = APIRouter()


@router.post("/scenario", response_model=IncidentRead)
async def create_demo_scenario(db: Session = Depends(get_db)):
    """
    Create a pre-populated demo hailstorm scenario.
    
    This endpoint creates a complete incident with all details filled in
    for demonstration purposes.
    """
    
    # Create demo incident
    demo_incident = Incident(
        farmer_name="Demo Farmer",
        contact="+91-9876543210",
        state="Uttarakhand",
        district="Chamoli",
        village="Gopeshwar",
        crop="mustard",
        season="Rabi",
        incident_type="hailstorm",
        incident_datetime=datetime.now() - timedelta(days=1),  # Yesterday
        reported_area=2.5,  # acres
        damage_description="Kal raat mere khet mein bahut tez baarish aur ole pade. Meri sarson ki fasal lagbhag 70% gir gayi hai. Patte kaafi damaged hain.",
        latitude=30.4167,
        longitude=79.3167,
        location_accuracy=50.0,
        workflow_status="collecting_evidence",
        client_id=f"demo_{datetime.now().timestamp()}"
    )
    
    db.add(demo_incident)
    db.commit()
    db.refresh(demo_incident)
    
    # Add demo conversation
    conversation = Conversation(
        incident_id=demo_incident.id,
        speaker="farmer",
        transcript="Kal raat mere khet mein bahut tez baarish aur ole pade. Meri sarson ki fasal gir gayi hai. Khet Chamoli district mein hai.",
        language="hi",
        interaction_mode="demo"
    )
    db.add(conversation)
    db.commit()
    
    return demo_incident
