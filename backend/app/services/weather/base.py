"""Base weather provider interface."""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WeatherResult(BaseModel):
    """Result of weather data lookup."""
    provider: str
    observation_date: str  # YYYY-MM-DD
    observed_at: Optional[datetime] = None
    rainfall_mm: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    temperature_max_c: Optional[float] = None
    temperature_min_c: Optional[float] = None
    temperature_mean_c: Optional[float] = None
    data_status: str = "available"  # available, unavailable_recent, demo_data, error
    is_simulated: bool = False
    raw_data: Optional[str] = None  # JSON string of raw response


class BaseWeatherProvider(ABC):
    """Abstract base class for weather data providers."""
    
    @abstractmethod
    async def get_weather(
        self,
        latitude: float,
        longitude: float,
        date: str  # YYYY-MM-DD format
    ) -> WeatherResult:
        """
        Get weather data for a specific location and date.
        
        Args:
            latitude: Latitude (-90 to 90)
            longitude: Longitude (-180 to 180)
            date: Date in YYYY-MM-DD format
            
        Returns:
            WeatherResult with weather observations
        """
        pass
