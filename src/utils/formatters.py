"""
Formatting utilities for the Travel Agent Application.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import json


def format_price(amount: float, currency: str = "USD") -> str:
    """
    Format a price with currency symbol.
    
    Args:
        amount: The price amount
        currency: Currency code (USD, EUR, GBP, etc.)
        
    Returns:
        Formatted price string
    """
    currency_symbols = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "JPY": "¥",
        "AUD": "A$",
        "CAD": "C$",
        "CHF": "CHF",
        "INR": "₹",
    }
    
    symbol = currency_symbols.get(currency, currency + " ")
    
    if currency == "JPY":
        return f"{symbol}{int(amount):,}"
    
    return f"{symbol}{amount:,.2f}"


def format_duration(minutes: int) -> str:
    """
    Format a duration from minutes to human-readable format.
    
    Args:
        minutes: Duration in minutes
        
    Returns:
        Formatted duration string (e.g., "2h 30m")
    """
    if minutes < 60:
        return f"{minutes}m"
    
    hours = minutes // 60
    remaining_minutes = minutes % 60
    
    if remaining_minutes == 0:
        return f"{hours}h"
    
    return f"{hours}h {remaining_minutes}m"


def format_date(date: datetime, format_type: str = "short") -> str:
    """
    Format a datetime object.
    
    Args:
        date: Datetime object
        format_type: Type of format (short, long, iso)
        
    Returns:
        Formatted date string
    """
    formats = {
        "short": "%b %d, %Y",
        "long": "%B %d, %Y",
        "time": "%I:%M %p",
        "datetime": "%b %d, %Y at %I:%M %p",
        "iso": "%Y-%m-%dT%H:%M:%S",
    }
    
    return date.strftime(formats.get(format_type, formats["short"]))


def format_flight_route(departure: str, arrival: str, stops: int = 0) -> str:
    """
    Format a flight route.
    
    Args:
        departure: Departure airport code
        arrival: Arrival airport code
        stops: Number of stops
        
    Returns:
        Formatted route string
    """
    if stops == 0:
        return f"{departure} → {arrival} (Direct)"
    elif stops == 1:
        return f"{departure} → {arrival} (1 stop)"
    else:
        return f"{departure} → {arrival} ({stops} stops)"


def format_hotel_stars(stars: float) -> str:
    """
    Format hotel star rating with emoji.
    
    Args:
        stars: Star rating (1-5)
        
    Returns:
        Star emoji string
    """
    full_stars = int(stars)
    half_star = stars % 1 >= 0.5
    
    result = "⭐" * full_stars
    if half_star:
        result += "½"
    
    return result


def format_itinerary_summary(itinerary: Dict[str, Any]) -> str:
    """
    Format an itinerary summary for display.
    
    Args:
        itinerary: Itinerary dictionary
        
    Returns:
        Formatted summary string
    """
    summary_parts = []
    
    destination = itinerary.get("destination", "Unknown")
    start_date = itinerary.get("start_date")
    end_date = itinerary.get("end_date")
    
    summary_parts.append(f"📍 Destination: {destination}")
    
    if start_date and end_date:
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)
        
        duration = (end_date - start_date).days
        summary_parts.append(f"📅 {format_date(start_date)} - {format_date(end_date)} ({duration} nights)")
    
    if "total_cost" in itinerary:
        summary_parts.append(f"💰 Total: {format_price(itinerary['total_cost'])}")
    
    if "flights" in itinerary:
        flight_count = len(itinerary["flights"])
        summary_parts.append(f"✈️ {flight_count} flight(s)")
    
    if "hotels" in itinerary:
        hotel_count = len(itinerary["hotels"])
        summary_parts.append(f"🏨 {hotel_count} accommodation(s)")
    
    if "activities" in itinerary:
        activity_count = len(itinerary["activities"])
        summary_parts.append(f"🎭 {activity_count} activity/activities")
    
    return "\n".join(summary_parts)


def format_traveler_profile(profile: Dict[str, Any]) -> str:
    """
    Format a traveler profile for display.
    
    Args:
        profile: Traveler profile dictionary
        
    Returns:
        Formatted profile string
    """
    lines = []
    
    if "name" in profile:
        lines.append(f"👤 {profile['name']}")
    
    if "preferences" in profile:
        prefs = profile["preferences"]
        if "travel_style" in prefs:
            lines.append(f"🎯 Style: {prefs['travel_style']}")
        if "budget_level" in prefs:
            lines.append(f"💰 Budget: {prefs['budget_level']}")
        if "interests" in prefs:
            interests = ", ".join(prefs["interests"][:5])
            lines.append(f"❤️ Interests: {interests}")
    
    return "\n".join(lines)


def to_json(data: Any, pretty: bool = False) -> str:
    """
    Convert data to JSON string.
    
    Args:
        data: Data to convert
        pretty: Whether to format with indentation
        
    Returns:
        JSON string
    """
    if pretty:
        return json.dumps(data, indent=2, default=str)
    return json.dumps(data, default=str)
