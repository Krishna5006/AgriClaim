"""Mock weather provider for demo mode."""
import json
from datetime import datetime
from app.services.weather.base import BaseWeatherProvider, WeatherResult


class MockWeatherProvider(BaseWeatherProvider):
    """Mock weather provider that returns demo weather data."""
    
    async def get_weather(
        self,
        latitude: float,
        longitude: float,
        date: str
    ) -> WeatherResult:
        """Return deterministic demo weather data."""
        
        # Demo hailstorm scenario
        demo_data = {
            "rainfall_mm": 48.0,
            "wind_speed_kmh": 72.0,
            "temperature_max_c": 12.0,
            "temperature_min_c": 4.0,
            "temperature_mean_c": 8.0
        }
        
        return WeatherResult(
            provider="mock",
            observation_date=date,
            observed_at=datetime.fromisoformat(f"{date}T12:00:00"),
            rainfall_mm=demo_data["rainfall_mm"],
            wind_speed_kmh=demo_data["wind_speed_kmh"],
            temperature_max_c=demo_data["temperature_max_c"],
            temperature_min_c=demo_data["temperature_min_c"],
            temperature_mean_c=demo_data["temperature_mean_c"],
            data_status="DEMO_DATA",
            is_simulated=True,
            raw_data=json.dumps(demo_data)
        )
