"""Weather schemas for API validation."""
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class WeatherRead(BaseModel):
    """Schema for reading weather records."""
    id: int
    incident_id: int
    provider: str
    requested_at: datetime
    observed_at: Optional[datetime] = None
    observation_date: Optional[str] = None
    rainfall_mm: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    temperature_max_c: Optional[float] = None
    temperature_min_c: Optional[float] = None
    temperature_mean_c: Optional[float] = None
    data_status: str
    is_simulated: bool
    
    model_config = ConfigDict(from_attributes=True)


# Alias for backward compatibility
WeatherRecordRead = WeatherRead
