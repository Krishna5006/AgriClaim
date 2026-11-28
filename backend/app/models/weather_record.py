"""Weather record database model."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class WeatherRecord(Base):
    """Weather record model for incident corroboration."""
    
    __tablename__ = "weather_records"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to incident
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Provider information
    provider = Column(String(100), nullable=False)  # open_meteo, mock, etc.
    requested_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Observation details
    observed_at = Column(DateTime(timezone=True))  # Date/time of weather observation
    observation_date = Column(String(20))  # YYYY-MM-DD format
    
    # Weather data
    rainfall_mm = Column(Float)
    wind_speed_kmh = Column(Float)
    temperature_max_c = Column(Float)
    temperature_min_c = Column(Float)
    temperature_mean_c = Column(Float)
    
    # Data quality
    data_status = Column(String(100), default="available")  # available, unavailable_recent, demo_data, error
    is_simulated = Column(Boolean, default=False)  # True for demo/mock data
    
    # Raw response for debugging
    raw_data_reference = Column(Text)  # JSON string of raw API response
    
    def __repr__(self):
        return f"<WeatherRecord(id={self.id}, incident_id={self.incident_id}, provider={self.provider})>"
