"""Weather API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

from app.core.database import get_db
from app.repositories.incident_repository import IncidentRepository
from app.config import get_weather_provider
from app.services.weather.base import BaseWeatherProvider, WeatherResult
from app.models.weather_record import WeatherRecord
from app.schemas.weather import WeatherRecordRead
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


def get_incident_repo(db: Session = Depends(get_db)) -> IncidentRepository:
    """Dependency to get incident repository."""
    return IncidentRepository(db)


@router.get("/incidents/{incident_id}/weather", response_model=WeatherRecordRead)
async def get_incident_weather(
    incident_id: int,
    force_refresh: bool = Query(False, description="Force fetch fresh data from weather API"),
    repo: IncidentRepository = Depends(get_incident_repo),
    db: Session = Depends(get_db)
):
    """
    Get weather data for an incident's location and date.
    
    This endpoint:
    1. Fetches the incident details (location + date)
    2. Checks if weather data already exists in database
    3. If not (or force_refresh=true), fetches from weather provider
    4. Stores the result and returns it
    
    Args:
        incident_id: ID of the incident
        force_refresh: If true, fetch fresh data even if cached data exists
        
    Returns:
        WeatherRecordRead with weather observations
        
    Raises:
        404: Incident not found
        400: Incident missing required location/date data
        500: Weather provider error
    """
    # Get incident
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    
    # Validate incident has required data
    if not incident.latitude or not incident.longitude:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incident missing location coordinates. Cannot fetch weather data."
        )
    
    if not incident.incident_datetime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incident missing date. Cannot fetch weather data."
        )
    
    # Check if weather record already exists (unless force_refresh)
    if not force_refresh:
        existing_record = db.query(WeatherRecord).filter(
            WeatherRecord.incident_id == incident_id
        ).first()
        
        if existing_record:
            logger.info(f"Returning cached weather data for incident {incident_id}")
            return existing_record
    
    # Fetch weather data from provider
    try:
        weather_provider: BaseWeatherProvider = get_weather_provider()
        
        # Format date as YYYY-MM-DD string
        date_str = incident.incident_datetime.strftime("%Y-%m-%d")
        
        logger.info(f"Fetching weather for incident {incident_id}: lat={incident.latitude}, lon={incident.longitude}, date={date_str}")
        
        result: WeatherResult = await weather_provider.get_weather(
            latitude=incident.latitude,
            longitude=incident.longitude,
            date=date_str
        )
        
        # Create or update weather record in database
        weather_record = db.query(WeatherRecord).filter(
            WeatherRecord.incident_id == incident_id
        ).first()
        
        if weather_record:
            # Update existing record
            weather_record.provider = result.provider
            weather_record.observation_date = datetime.fromisoformat(result.observation_date)
            weather_record.observed_at = result.observed_at
            weather_record.rainfall_mm = result.rainfall_mm
            weather_record.wind_speed_kmh = result.wind_speed_kmh
            weather_record.temperature_max_c = result.temperature_max_c
            weather_record.temperature_min_c = result.temperature_min_c
            weather_record.temperature_mean_c = result.temperature_mean_c
            weather_record.data_status = result.data_status
            weather_record.is_simulated = result.is_simulated
            weather_record.raw_data_reference = result.raw_data
        else:
            # Create new record
            weather_record = WeatherRecord(
                incident_id=incident_id,
                provider=result.provider,
                observation_date=datetime.fromisoformat(result.observation_date),
                observed_at=result.observed_at,
                rainfall_mm=result.rainfall_mm,
                wind_speed_kmh=result.wind_speed_kmh,
                temperature_max_c=result.temperature_max_c,
                temperature_min_c=result.temperature_min_c,
                temperature_mean_c=result.temperature_mean_c,
                data_status=result.data_status,
                is_simulated=result.is_simulated,
                raw_data_reference=result.raw_data
            )
            db.add(weather_record)
        
        db.commit()
        db.refresh(weather_record)
        
        logger.info(f"Weather data saved for incident {incident_id}: status={result.data_status}")
        return weather_record
        
    except Exception as e:
        logger.error(f"Error fetching weather data for incident {incident_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch weather data: {str(e)}"
        )


@router.get("/incidents/{incident_id}/deadline", response_model=dict)
async def get_incident_deadline(
    incident_id: int,
    repo: IncidentRepository = Depends(get_incident_repo)
):
    """
    Calculate the 72-hour deadline for an incident submission.
    
    Per PMFBY rules, farmers must report crop loss within 72 hours of the incident.
    This endpoint calculates:
    - The deadline timestamp
    - Hours remaining (or overdue)
    - Status (pending, warning, overdue)
    
    Args:
        incident_id: ID of the incident
        
    Returns:
        Dict with deadline information
        
    Raises:
        404: Incident not found
        400: Incident missing date
    """
    # Get incident
    incident = repo.get_by_id(incident_id)
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident with ID {incident_id} not found"
        )
    
    # Validate incident has date
    if not incident.incident_datetime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incident missing date. Cannot calculate deadline."
        )
    
    # Calculate deadline (72 hours from incident)
    deadline = incident.incident_datetime + timedelta(hours=72)
    now = datetime.now()
    
    # Calculate time remaining
    time_remaining = deadline - now
    hours_remaining = time_remaining.total_seconds() / 3600
    
    # Determine status
    if hours_remaining > 24:
        status_text = "pending"  # More than 24 hours remaining
    elif hours_remaining > 0:
        status_text = "warning"  # Less than 24 hours remaining
    else:
        status_text = "overdue"  # Past deadline
    
    return {
        "incident_id": incident_id,
        "incident_date": incident.incident_datetime.isoformat(),
        "deadline": deadline.isoformat(),
        "current_time": now.isoformat(),
        "hours_remaining": round(hours_remaining, 1),
        "status": status_text,
        "is_overdue": hours_remaining < 0,
        "message": _get_deadline_message(hours_remaining)
    }


def _get_deadline_message(hours_remaining: float) -> str:
    """Generate a user-friendly deadline message."""
    if hours_remaining > 48:
        return "You have plenty of time to complete your submission."
    elif hours_remaining > 24:
        return "You have more than 24 hours remaining. Please complete your submission soon."
    elif hours_remaining > 12:
        return "⚠️ Less than 24 hours remaining! Please complete your submission today."
    elif hours_remaining > 0:
        return "🚨 URGENT: Less than 12 hours remaining! Complete your submission immediately."
    else:
        hours_overdue = abs(hours_remaining)
        return f"❌ Deadline passed {round(hours_overdue, 1)} hours ago. Contact your insurance company directly."
