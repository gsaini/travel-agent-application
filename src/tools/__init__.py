"""
Tools module for the Travel Agent Application.

This module contains all tools for interacting with travel APIs.
"""

from src.tools.flight_search import (
    search_flights_api,
    get_flight_details,
    compare_flight_prices,
)
from src.tools.hotel_search import (
    search_hotels_api,
    get_hotel_details,
    compare_hotel_prices,
)
from src.tools.activity_search import (
    search_activities_api,
    get_activity_details,
)
from src.tools.weather import get_weather_forecast
from src.tools.maps import get_location_info, calculate_distance

__all__ = [
    "search_flights_api",
    "get_flight_details",
    "compare_flight_prices",
    "search_hotels_api",
    "get_hotel_details",
    "compare_hotel_prices",
    "search_activities_api",
    "get_activity_details",
    "get_weather_forecast",
    "get_location_info",
    "calculate_distance",
]
