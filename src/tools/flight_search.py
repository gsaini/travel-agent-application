"""
Flight search tools for the Travel Agent Application.

This module provides functions for searching and comparing flight options.
In production, these would integrate with real APIs like Amadeus, Skyscanner, etc.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import random

from src.utils.logger import get_logger

logger = get_logger(__name__)


def search_flights_api(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: Optional[str] = None,
    passengers: int = 1,
    cabin_class: str = "economy"
) -> Dict[str, Any]:
    """
    Search for available flights.
    
    In production, this would call the Amadeus or Skyscanner API.
    Currently returns mock data for demonstration.
    
    Args:
        origin: Origin airport code
        destination: Destination airport code
        departure_date: Departure date (YYYY-MM-DD)
        return_date: Return date for round trip
        passengers: Number of passengers
        cabin_class: Cabin class (economy, business, first)
        
    Returns:
        Dictionary with flight search results
    """
    logger.info(f"Searching flights: {origin} -> {destination}")
    
    # Mock airline data
    airlines = [
        {"code": "AA", "name": "American Airlines"},
        {"code": "UA", "name": "United Airlines"},
        {"code": "DL", "name": "Delta Air Lines"},
        {"code": "AF", "name": "Air France"},
        {"code": "BA", "name": "British Airways"},
        {"code": "LH", "name": "Lufthansa"},
    ]
    
    # Generate mock flights
    flights = []
    base_price = random.randint(400, 1200)
    
    for i in range(5):
        airline = random.choice(airlines)
        is_direct = random.random() > 0.4
        
        flight = {
            "id": f"FL-{airline['code']}-{random.randint(1000, 9999)}",
            "airline": airline,
            "origin": origin,
            "destination": destination,
            "departure_date": departure_date,
            "departure_time": f"{random.randint(6, 22):02d}:{random.choice(['00', '15', '30', '45'])}",
            "arrival_time": f"{random.randint(6, 22):02d}:{random.choice(['00', '15', '30', '45'])}",
            "duration_minutes": random.randint(180, 720) if not is_direct else random.randint(180, 420),
            "stops": 0 if is_direct else random.randint(1, 2),
            "price": round(base_price * (0.8 + random.random() * 0.5) * passengers, 2),
            "cabin_class": cabin_class,
            "baggage_included": is_direct or random.random() > 0.5,
            "refundable": random.random() > 0.7,
        }
        
        if return_date:
            flight["return_date"] = return_date
            flight["return_time"] = f"{random.randint(6, 22):02d}:{random.choice(['00', '15', '30', '45'])}"
            flight["price"] = round(flight["price"] * 1.8, 2)  # Round trip pricing
        
        flights.append(flight)
    
    # Sort by price
    flights.sort(key=lambda x: x["price"])
    
    return {
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date,
        "return_date": return_date,
        "passengers": passengers,
        "cabin_class": cabin_class,
        "flights": flights,
        "total_results": len(flights),
        "searched_at": datetime.utcnow().isoformat(),
    }


def get_flight_details(flight_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific flight.
    
    Args:
        flight_id: Flight identifier
        
    Returns:
        Detailed flight information
    """
    logger.info(f"Getting flight details: {flight_id}")
    
    return {
        "id": flight_id,
        "segments": [
            {
                "departure": {
                    "airport": "JFK",
                    "terminal": "4",
                    "time": "08:30"
                },
                "arrival": {
                    "airport": "CDG",
                    "terminal": "2E",
                    "time": "21:45"
                },
                "duration": "7h 15m",
                "aircraft": "Boeing 777-300ER",
                "amenities": ["In-flight entertainment", "USB power", "Wi-Fi available"]
            }
        ],
        "baggage": {
            "carry_on": "1 bag (22x14x9 in)",
            "checked": "1 bag up to 50 lbs included",
            "additional_bag_fee": 75
        },
        "fare_rules": {
            "changes_allowed": True,
            "change_fee": 200,
            "refundable": False,
            "cancellation_fee": "Full fare"
        },
        "seat_selection": {
            "available": True,
            "prices": {"standard": 0, "extra_legroom": 85, "preferred": 45}
        }
    }


def compare_flight_prices(
    origin: str,
    destination: str,
    departure_date: str,
    flexibility_days: int = 3
) -> Dict[str, Any]:
    """
    Compare flight prices across different dates.
    
    Args:
        origin: Origin airport code
        destination: Destination airport code
        departure_date: Target departure date
        flexibility_days: Days to check before/after
        
    Returns:
        Price comparison across dates
    """
    logger.info(f"Comparing prices: {origin} -> {destination} around {departure_date}")
    
    base_date = datetime.strptime(departure_date, "%Y-%m-%d")
    base_price = random.randint(400, 800)
    
    prices = []
    for i in range(-flexibility_days, flexibility_days + 1):
        check_date = base_date + timedelta(days=i)
        
        # Simulate price variation
        day_factor = 1.0
        if check_date.weekday() in [4, 5, 6]:  # Fri-Sun more expensive
            day_factor = 1.2
        elif check_date.weekday() in [1, 2]:  # Tue-Wed cheaper
            day_factor = 0.85
        
        prices.append({
            "date": check_date.strftime("%Y-%m-%d"),
            "day_of_week": check_date.strftime("%A"),
            "lowest_price": round(base_price * day_factor * (0.9 + random.random() * 0.2), 2),
            "is_target_date": i == 0
        })
    
    # Find cheapest
    cheapest = min(prices, key=lambda x: x["lowest_price"])
    
    return {
        "origin": origin,
        "destination": destination,
        "target_date": departure_date,
        "prices": prices,
        "cheapest_date": cheapest["date"],
        "cheapest_price": cheapest["lowest_price"],
        "potential_savings": round(prices[flexibility_days]["lowest_price"] - cheapest["lowest_price"], 2)
    }
