# weather_api.py — OpenWeatherMap forecast + rain-skip logic
import requests, logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

@dataclass
class WeatherForecast:
    city: str
    rain_expected_24h: bool
    rain_amount_mm: float
    temperature_celsius: float
    humidity_percent: float
    description: str
    fetched_at: datetime


class WeatherService:
    """
    Calls OpenWeatherMap 5-day/3-hour forecast API.
    Sums rain over next 8 intervals (24h). If total >= threshold, skip irrigation.
    Defaults to irrigate on API failure (to prevent crop damage).
    """
    BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"

    def __init__(self, api_key: str, city: str, country: str, threshold_mm: float = 5.0):
        self.api_key    = api_key
        self.city       = city
        self.country    = country
        self.threshold  = threshold_mm

    def get_forecast(self) -> Optional[WeatherForecast]:
        try:
            r = requests.get(self.BASE_URL, params={
                "q": f"{self.city},{self.country}", "appid": self.api_key,
                "units": "metric", "cnt": 8
            }, timeout=10)
            r.raise_for_status()
            data = r.json()
            rain_mm = sum(item.get("rain", {}).get("3h", 0.0) for item in data["list"])
            cur     = data["list"][0]
            return WeatherForecast(
                city=self.city,
                rain_expected_24h=(rain_mm >= self.threshold),
                rain_amount_mm=round(rain_mm, 2),
                temperature_celsius=round(cur["main"]["temp"], 1),
                humidity_percent=cur["main"]["humidity"],
                description=cur["weather"][0]["description"].capitalize(),
                fetched_at=datetime.now(),
            )
        except Exception as e:
            logger.error(f"Weather API error: {e}")
            return None

    def should_skip_irrigation(self) -> bool:
        f = self.get_forecast()
        if f is None:
            logger.warning("Weather unavailable — defaulting to irrigate.")
            return False
        action = "SKIP" if f.rain_expected_24h else "IRRIGATE"
        logger.info(f"Weather: {f.description}, rain={f.rain_amount_mm}mm → {action}")
        return f.rain_expected_24h
