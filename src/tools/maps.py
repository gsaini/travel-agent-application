"""
Maps and location tools for the Travel Agent Application.

This module provides location and mapping utilities.
In production, this would integrate with Google Maps or similar APIs.
"""

from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
import math

from src.utils.logger import get_logger

logger = get_logger(__name__)


# Major city coordinates for distance calculations
CITY_COORDINATES = {
    "New York": (40.7128, -74.0060),
    "Los Angeles": (34.0522, -118.2437),
    "Paris": (48.8566, 2.3522),
    "London": (51.5074, -0.1278),
    "Tokyo": (35.6762, 139.6503),
    "Sydney": (-33.8688, 151.2093),
    "Dubai": (25.2048, 55.2708),
    "Singapore": (1.3521, 103.8198),
    "Rome": (41.9028, 12.4964),
    "Barcelona": (41.3851, 2.1734),
    "Amsterdam": (52.3676, 4.9041),
    "Bangkok": (13.7563, 100.5018),
    "Hong Kong": (22.3193, 114.1694),
    "San Francisco": (37.7749, -122.4194),
    "Miami": (25.7617, -80.1918),
}


def calculate_distance(
    origin: str,
    destination: str
) -> Dict[str, Any]:
    """
    Calculate distance between two cities.
    
    Args:
        origin: Origin city name
        destination: Destination city name
        
    Returns:
        Distance information
    """
    logger.info(f"Calculating distance: {origin} to {destination}")
    
    origin_coords = CITY_COORDINATES.get(origin)
    dest_coords = CITY_COORDINATES.get(destination)
    
    if not origin_coords or not dest_coords:
        return {
            "origin": origin,
            "destination": destination,
            "error": "Coordinates not found for one or both cities"
        }
    
    # Haversine formula for distance
    lat1, lon1 = math.radians(origin_coords[0]), math.radians(origin_coords[1])
    lat2, lon2 = math.radians(dest_coords[0]), math.radians(dest_coords[1])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Earth's radius in kilometers
    r = 6371
    distance_km = round(c * r, 1)
    distance_miles = round(distance_km * 0.621371, 1)
    
    # Estimate flight time (rough calculation)
    avg_speed_kmh = 850  # Average commercial flight speed
    flight_hours = distance_km / avg_speed_kmh
    
    return {
        "origin": origin,
        "destination": destination,
        "distance_km": distance_km,
        "distance_miles": distance_miles,
        "estimated_flight_time": f"{int(flight_hours)}h {int((flight_hours % 1) * 60)}m",
        "coordinates": {
            "origin": origin_coords,
            "destination": dest_coords
        }
    }


def get_location_info(location: str) -> Dict[str, Any]:
    """
    Get information about a location.
    
    Args:
        location: City or place name
        
    Returns:
        Location information
    """
    logger.info(f"Getting location info: {location}")
    
    location_data = {
        "Paris": {
            "country": "France",
            "timezone": "Europe/Paris",
            "currency": {"code": "EUR", "symbol": "€", "name": "Euro"},
            "language": "French",
            "electricity": {"voltage": 230, "plug_type": "C, E"},
            "driving_side": "right",
            "emergency_number": "112",
            "tipping": "Service usually included, round up for good service",
            "public_transport": {
                "metro": True,
                "bus": True,
                "trains": True,
                "tourist_pass": "Paris Visite Pass"
            }
        },
        "Tokyo": {
            "country": "Japan",
            "timezone": "Asia/Tokyo",
            "currency": {"code": "JPY", "symbol": "¥", "name": "Japanese Yen"},
            "language": "Japanese",
            "electricity": {"voltage": 100, "plug_type": "A, B"},
            "driving_side": "left",
            "emergency_number": "110 (police), 119 (fire/ambulance)",
            "tipping": "Not customary, can be considered rude",
            "public_transport": {
                "metro": True,
                "bus": True,
                "trains": True,
                "tourist_pass": "JR Pass, Tokyo Subway Ticket"
            }
        },
        "London": {
            "country": "United Kingdom",
            "timezone": "Europe/London",
            "currency": {"code": "GBP", "symbol": "£", "name": "British Pound"},
            "language": "English",
            "electricity": {"voltage": 230, "plug_type": "G"},
            "driving_side": "left",
            "emergency_number": "999",
            "tipping": "10-15% in restaurants",
            "public_transport": {
                "metro": True,
                "bus": True,
                "trains": True,
                "tourist_pass": "Oyster Card, Travelcard"
            }
        },
        "default": {
            "country": "Unknown",
            "timezone": "Check locally",
            "currency": {"code": "Check locally", "symbol": "", "name": "Local currency"},
            "language": "Check locally",
            "electricity": {"voltage": "Check locally", "plug_type": "Check locally"},
            "driving_side": "Check locally",
            "emergency_number": "Check locally",
            "tipping": "Check local customs",
            "public_transport": {"note": "Check local options"}
        }
    }
    
    data = location_data.get(location, location_data["default"])
    
    return {
        "location": location,
        "coordinates": CITY_COORDINATES.get(location),
        **data,
        "visa_note": "Check visa requirements for your nationality"
    }


def get_nearby_airports(city: str) -> Dict[str, Any]:
    """
    Get nearby airports for a city.
    
    Args:
        city: City name
        
    Returns:
        List of nearby airports
    """
    airports = {
        "New York": [
            {"code": "JFK", "name": "John F. Kennedy International", "distance_km": 25},
            {"code": "LGA", "name": "LaGuardia", "distance_km": 13},
            {"code": "EWR", "name": "Newark Liberty International", "distance_km": 18}
        ],
        "Paris": [
            {"code": "CDG", "name": "Charles de Gaulle", "distance_km": 25},
            {"code": "ORY", "name": "Orly", "distance_km": 14}
        ],
        "London": [
            {"code": "LHR", "name": "Heathrow", "distance_km": 24},
            {"code": "LGW", "name": "Gatwick", "distance_km": 45},
            {"code": "STN", "name": "Stansted", "distance_km": 55},
            {"code": "LTN", "name": "Luton", "distance_km": 50},
            {"code": "LCY", "name": "London City", "distance_km": 10}
        ],
        "Tokyo": [
            {"code": "NRT", "name": "Narita International", "distance_km": 60},
            {"code": "HND", "name": "Haneda", "distance_km": 15}
        ],
        "default": [
            {"code": "XXX", "name": "Main International Airport", "distance_km": 20}
        ]
    }
    
    return {
        "city": city,
        "airports": airports.get(city, airports["default"])
    }


def get_transportation_options(
    origin: str,
    destination: str
) -> Dict[str, Any]:
    """
    Get transportation options between two points.
    
    Args:
        origin: Starting point
        destination: Ending point
        
    Returns:
        Available transportation options
    """
    return {
        "origin": origin,
        "destination": destination,
        "options": [
            {
                "mode": "Metro/Subway",
                "estimated_time": "30-45 min",
                "estimated_cost": "$2-5",
                "convenience": "High",
                "tip": "Avoid rush hours (8-9am, 5-7pm)"
            },
            {
                "mode": "Taxi/Uber",
                "estimated_time": "20-35 min",
                "estimated_cost": "$15-30",
                "convenience": "Very High",
                "tip": "Traffic dependent, book ahead during peak times"
            },
            {
                "mode": "Bus",
                "estimated_time": "45-60 min",
                "estimated_cost": "$1-3",
                "convenience": "Medium",
                "tip": "Scenic but slower option"
            },
            {
                "mode": "Walking",
                "estimated_time": "Varies",
                "estimated_cost": "Free",
                "convenience": "Medium",
                "tip": "Best for exploring neighborhoods"
            }
        ]
    }
