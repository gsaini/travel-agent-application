"""
Weather tools for the Travel Agent Application.

This module provides weather information for travel destinations.
In production, this would integrate with OpenWeatherMap or similar APIs.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import random

from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_weather_forecast(
    location: str,
    date: Optional[str] = None,
    days: int = 7
) -> Dict[str, Any]:
    """
    Get weather forecast for a location.
    
    Args:
        location: City or location name
        date: Start date for forecast (optional, defaults to today)
        days: Number of days to forecast
        
    Returns:
        Weather forecast data
    """
    logger.info(f"Getting weather forecast for {location}")
    
    # Mock weather data based on typical climate
    climate_data = {
        "Paris": {"temp_range": (5, 25), "rain_chance": 0.3, "conditions": ["Partly Cloudy", "Cloudy", "Sunny", "Rain"]},
        "Tokyo": {"temp_range": (10, 30), "rain_chance": 0.2, "conditions": ["Sunny", "Partly Cloudy", "Cloudy"]},
        "New York": {"temp_range": (0, 28), "rain_chance": 0.25, "conditions": ["Sunny", "Partly Cloudy", "Cloudy", "Rain"]},
        "London": {"temp_range": (5, 22), "rain_chance": 0.4, "conditions": ["Cloudy", "Rain", "Partly Cloudy", "Overcast"]},
        "Sydney": {"temp_range": (15, 32), "rain_chance": 0.15, "conditions": ["Sunny", "Partly Cloudy", "Clear"]},
        "default": {"temp_range": (15, 28), "rain_chance": 0.2, "conditions": ["Sunny", "Partly Cloudy", "Cloudy"]},
    }
    
    climate = climate_data.get(location, climate_data["default"])
    
    try:
        start_date = datetime.strptime(date, "%Y-%m-%d") if date else datetime.now()
    except:
        start_date = datetime.now()
    
    forecast = []
    for i in range(days):
        forecast_date = start_date + timedelta(days=i)
        temp_low, temp_high = climate["temp_range"]
        
        # Add some seasonal variation based on month
        month = forecast_date.month
        seasonal_factor = 1.0
        if month in [12, 1, 2]:  # Winter
            seasonal_factor = 0.6
        elif month in [6, 7, 8]:  # Summer
            seasonal_factor = 1.2
        
        high_temp = round(temp_high * seasonal_factor + random.randint(-3, 3))
        low_temp = round(temp_low * seasonal_factor + random.randint(-3, 3))
        
        day_forecast = {
            "date": forecast_date.strftime("%Y-%m-%d"),
            "day_of_week": forecast_date.strftime("%A"),
            "condition": random.choice(climate["conditions"]),
            "temperature": {
                "high_c": high_temp,
                "low_c": low_temp,
                "high_f": round(high_temp * 9/5 + 32),
                "low_f": round(low_temp * 9/5 + 32),
            },
            "precipitation_chance": round(climate["rain_chance"] * random.uniform(0.5, 1.5) * 100),
            "humidity": random.randint(40, 80),
            "wind_speed_kmh": random.randint(5, 25),
            "uv_index": random.randint(1, 10),
        }
        forecast.append(day_forecast)
    
    # Summary for packing recommendations
    avg_high = sum(f["temperature"]["high_c"] for f in forecast) / len(forecast)
    avg_low = sum(f["temperature"]["low_c"] for f in forecast) / len(forecast)
    rain_days = sum(1 for f in forecast if f["precipitation_chance"] > 30)
    
    packing_tips = []
    if avg_high > 25:
        packing_tips.append("Light, breathable clothing")
        packing_tips.append("Sunscreen and sunglasses")
    if avg_low < 15:
        packing_tips.append("Layers for cooler evenings")
    if rain_days > 2:
        packing_tips.append("Umbrella or rain jacket")
    if avg_high > 20:
        packing_tips.append("Comfortable walking sandals")
    else:
        packing_tips.append("Closed-toe comfortable shoes")
    
    return {
        "location": location,
        "forecast_start": forecast[0]["date"],
        "forecast_end": forecast[-1]["date"],
        "forecast": forecast,
        "summary": {
            "average_high_c": round(avg_high),
            "average_low_c": round(avg_low),
            "rainy_days": rain_days,
            "overall_condition": "Mostly " + max(
                set([f["condition"] for f in forecast]),
                key=[f["condition"] for f in forecast].count
            )
        },
        "packing_tips": packing_tips,
        "generated_at": datetime.utcnow().isoformat(),
    }


def get_best_time_to_visit(location: str) -> Dict[str, Any]:
    """
    Get the best time to visit a destination.
    
    Args:
        location: Destination name
        
    Returns:
        Best time to visit information
    """
    best_times = {
        "Paris": {
            "best_months": ["April", "May", "June", "September", "October"],
            "peak_season": ["June", "July", "August"],
            "budget_months": ["November", "February", "March"],
            "weather_note": "Spring and fall offer mild weather and fewer crowds",
            "events": ["Bastille Day (July)", "Fashion Week (March, October)", "Christmas Markets (December)"]
        },
        "Tokyo": {
            "best_months": ["March", "April", "October", "November"],
            "peak_season": ["Late March - Early April (Cherry Blossoms)", "Golden Week (May)"],
            "budget_months": ["January", "February", "June"],
            "weather_note": "Cherry blossom season is beautiful but crowded",
            "events": ["Cherry Blossom Festival (March-April)", "Autumn Leaves (November)", "New Year (January)"]
        },
        "default": {
            "best_months": ["April", "May", "September", "October"],
            "peak_season": ["June", "July", "August"],
            "budget_months": ["January", "February", "November"],
            "weather_note": "Shoulder seasons typically offer best balance of weather and value",
            "events": ["Check local calendar for festivals and events"]
        }
    }
    
    data = best_times.get(location, best_times["default"])
    
    return {
        "location": location,
        **data,
        "tip": "Book 2-3 months ahead for peak season, last-minute deals often available in budget months"
    }
