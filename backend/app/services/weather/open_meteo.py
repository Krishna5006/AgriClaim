"""Open-Meteo weather provider."""
import httpx
import json
from datetime import datetime, timedelta
from app.services.weather.base import BaseWeatherProvider, WeatherResult
import logging

logger = logging.getLogger(__name__)


class OpenMeteoWeatherProvider(BaseWeatherProvider):
    """Weather provider using Open-Meteo Archive API (free, no key required)."""
    
    BASE_URL = "https://archive-api.open-meteo.com/v1/archive"
    TIMEOUT = 10.0
    
    async def get_weather(
        self,
        latitude: float,
        longitude: float,
        date: str
    ) -> WeatherResult:
        """Fetch weather data from Open-Meteo."""
        
        # Check if date is too recent (last 5-7 days unavailable)
        try:
            date_obj = datetime.fromisoformat(date)
            days_ago = (datetime.now() - date_obj).days
            
            if days_ago < 7:
                logger.warning(f"Date {date} is too recent for Open-Meteo historical data")
                return WeatherResult(
                    provider="open_meteo",
                    observation_date=date,
                    data_status="UNAVAILABLE_RECENT",
                    is_simulated=False,
                    raw_data=json.dumps({
                        "error": "Historical data not yet available for recent dates",
                        "note": "Open-Meteo historical data is 5-7 days behind real-time"
                    })
                )
        except ValueError:
            logger.error(f"Invalid date format: {date}")
            return WeatherResult(
                provider="open_meteo",
                observation_date=date,
                data_status="error",
                is_simulated=False,
                raw_data=json.dumps({"error": "Invalid date format"})
            )
        
        # Validate coordinates
        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            logger.error(f"Invalid coordinates: lat={latitude}, lon={longitude}")
            return WeatherResult(
                provider="open_meteo",
                observation_date=date,
                data_status="error",
                is_simulated=False,
                raw_data=json.dumps({"error": "Invalid coordinates"})
            )
        
        # Fetch weather data
        try:
            async with httpx.AsyncClient(timeout=self.TIMEOUT) as client:
                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "start_date": date,
                    "end_date": date,
                    "daily": "precipitation_sum,windspeed_10m_max,temperature_2m_max,temperature_2m_min,temperature_2m_mean",
                    "timezone": "auto"
                }
                
                response = await client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Extract daily data
                daily = data.get("daily", {})
                
                # Get values for the requested date (first index since we query single day)
                result = WeatherResult(
                    provider="open_meteo",
                    observation_date=date,
                    observed_at=datetime.fromisoformat(f"{date}T12:00:00"),
                    rainfall_mm=daily.get("precipitation_sum", [None])[0],
                    wind_speed_kmh=daily.get("windspeed_10m_max", [None])[0],
                    temperature_max_c=daily.get("temperature_2m_max", [None])[0],
                    temperature_min_c=daily.get("temperature_2m_min", [None])[0],
                    temperature_mean_c=daily.get("temperature_2m_mean", [None])[0],
                    data_status="available",
                    is_simulated=False,
                    raw_data=json.dumps(data)
                )
                
                logger.info(f"Successfully fetched weather data for {date}")
                return result
                
        except httpx.TimeoutException:
            logger.error(f"Timeout fetching weather data for {date}")
            return WeatherResult(
                provider="open_meteo",
                observation_date=date,
                data_status="error",
                is_simulated=False,
                raw_data=json.dumps({"error": "Request timeout"})
            )
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching weather data: {e}")
            return WeatherResult(
                provider="open_meteo",
                observation_date=date,
                data_status="error",
                is_simulated=False,
                raw_data=json.dumps({"error": str(e)})
            )
        except Exception as e:
            logger.error(f"Unexpected error fetching weather data: {e}")
            return WeatherResult(
                provider="open_meteo",
                observation_date=date,
                data_status="error",
                is_simulated=False,
                raw_data=json.dumps({"error": "Unexpected error occurred"})
            )
