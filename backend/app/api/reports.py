"""Report generation API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
import os
import uuid
import logging

from app.core.database import get_db
from app.repositories.incident_repository import IncidentRepository
from app.services.report_generator import PMFBYReportGenerator
from app.models.weather_record import WeatherRecord
from app.models.evidence import Evidence
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


def get_incident_repo(db: Session = Depends(get_db)) -> IncidentRepository:
    """Dependency to get incident repository."""
    return IncidentRepository(db)


@router.get("/incidents/{incident_id}/report/preview", response_model=dict)
async def preview_report(
    incident_id: int,
    repo: IncidentRepository = Depends(get_incident_repo),
    db: Session = Depends(get_db)
):
    """
    Preview report data before generating PDF.
    
    Returns all data that will be included in the PDF report without
    actually generating the file. Useful for validation and preview UIs.
    
    Args:
        incident_id: ID of the incident
        
    Returns:
        Dict with incident, evidence, weather data and report status
        
    Raises:
        404: Incident not found
    """
    # Get incident
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    
    # Get evidence
    evidence = db.query(Evidence).filter(Evidence.incident_id == incident_id).all()
    
    # Get weather data
    weather = db.query(WeatherRecord).filter(
        WeatherRecord.incident_id == incident_id
    ).first()
    
    # Check completeness
    missing_items = []
    warnings = []
    
    # Required fields
    if not incident.farmer_name:
        missing_items.append("Farmer name")
    if not incident.contact:
        missing_items.append("Farmer phone")
    if not incident.village:
        missing_items.append("Location name")
    if not incident.crop:
        missing_items.append("Crop type")
    if not incident.incident_type:
        missing_items.append("Incident type")
    if not incident.incident_datetime:
        missing_items.append("Incident date")
    if not incident.latitude or not incident.longitude:
        missing_items.append("GPS coordinates")
    
    # Evidence warnings
    photo_count = len([e for e in evidence if e.evidence_type == 'photo'])
    if photo_count < 3:
        warnings.append(f"Only {photo_count} photos attached. Recommended: at least 3")
    
    if not weather:
        warnings.append("Weather data not fetched")
    elif weather.data_status != 'available':
        warnings.append(f"Weather data status: {weather.data_status}")
    
    # Build response
    return {
        "incident": {
            "id": incident.id,
            "farmer_name": incident.farmer_name,
            "farmer_phone": incident.contact,
            "location_name": incident.village,
            "crop_type": incident.crop,
            "incident_type": incident.incident_type,
            "incident_date": incident.incident_datetime.isoformat() if incident.incident_datetime else None,
            "damage_description": incident.damage_description,
            "estimated_loss_percentage": None,  # Not in model
        },
        "evidence": {
            "total": len(evidence),
            "photos": photo_count,
            "videos": len([e for e in evidence if e.evidence_type == 'video']),
            "documents": len([e for e in evidence if e.evidence_type == 'document']),
            "items": [
                {
                    "id": e.id,
                    "type": e.evidence_type,
                    "description": e.description,
                    "captured_at": e.captured_at.isoformat() if e.captured_at else None,
                }
                for e in evidence
            ]
        },
        "weather": {
            "available": weather is not None,
            "status": weather.data_status if weather else None,
            "provider": weather.provider if weather else None,
            "rainfall_mm": weather.rainfall_mm if weather else None,
        } if weather else None,
        "report_status": {
            "is_complete": len(missing_items) == 0,
            "missing_items": missing_items,
            "warnings": warnings,
            "can_generate": len(missing_items) == 0,  # Can generate even with warnings
        }
    }


@router.post("/incidents/{incident_id}/report/generate", response_class=FileResponse)
async def generate_report(
    incident_id: int,
    repo: IncidentRepository = Depends(get_incident_repo),
    db: Session = Depends(get_db)
):
    """
    Generate PDF report for an incident.
    
    Creates a comprehensive PDF report including all incident details,
    evidence summary, weather data, and submission guidelines.
    
    Args:
        incident_id: ID of the incident
        
    Returns:
        FileResponse with PDF file
        
    Raises:
        404: Incident not found
        400: Missing required incident data
        500: Report generation failed
    """
    # Get incident
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    
    # Validate required fields
    missing = []
    if not incident.farmer_name:
        missing.append("farmer_name")
    if not incident.incident_datetime:
        missing.append("incident_datetime")
    if not incident.incident_type:
        missing.append("incident_type")
    
    if missing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot generate report: missing required fields: {', '.join(missing)}"
        )
    
    # Get evidence
    evidence = db.query(Evidence).filter(Evidence.incident_id == incident_id).all()
    
    # Get weather data
    weather = db.query(WeatherRecord).filter(
        WeatherRecord.incident_id == incident_id
    ).first()
    
    # Prepare data dictionaries for report generator
    incident_dict = {
        "id": incident.id,
        "farmer_name": incident.farmer_name,
        "farmer_phone": incident.contact,
        "location_name": incident.village,
        "survey_number": None,  # Not in demo model
        "crop_type": incident.crop,
        "crop_variety": None,  # Not in demo model
        "sowing_date": None,  # Not in demo model
        "area_acres": incident.reported_area,
        "incident_type": incident.incident_type,
        "incident_date": incident.incident_datetime,
        "estimated_loss_percentage": None,  # Not in demo model
        "damage_description": incident.damage_description,
        "latitude": incident.latitude,
        "longitude": incident.longitude,
        "gps_accuracy_meters": incident.location_accuracy,
    }
    
    evidence_list = [
        {
            "id": e.id,
            "evidence_type": e.evidence_type,
            "description": e.description,
            "file_path": e.file_path,
            "captured_at": e.captured_at,
        }
        for e in evidence
    ]
    
    weather_dict = None
    if weather:
        weather_dict = {
            "provider": weather.provider,
            "observation_date": weather.observation_date,
            "rainfall_mm": weather.rainfall_mm,
            "wind_speed_kmh": weather.wind_speed_kmh,
            "temperature_max_c": weather.temperature_max_c,
            "temperature_min_c": weather.temperature_min_c,
            "temperature_mean_c": weather.temperature_mean_c,
            "data_status": weather.data_status,
        }
    
    # Generate PDF
    try:
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join(settings.upload_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        # Generate unique filename
        filename = f"agriclaim_report_{incident_id}_{uuid.uuid4().hex[:8]}.pdf"
        output_path = os.path.join(reports_dir, filename)
        
        # Generate report
        generator = PMFBYReportGenerator()
        generator.generate_report(
            incident=incident_dict,
            evidence=evidence_list,
            weather=weather_dict,
            output_path=output_path
        )
        
        logger.info(f"Report generated successfully for incident {incident_id}")
        
        # Return file
        return FileResponse(
            path=output_path,
            media_type="application/pdf",
            filename=f"PMFBY_Claim_Report_{incident_id}.pdf",
            headers={
                "Content-Disposition": f'attachment; filename="PMFBY_Claim_Report_{incident_id}.pdf"'
            }
        )
        
    except Exception as e:
        logger.error(f"Error generating report for incident {incident_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report: {str(e)}"
        )
