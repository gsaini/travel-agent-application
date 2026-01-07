"""
Hotel search tools for the Travel Agent Application.

This module provides functions for searching and comparing hotel options.
In production, these would integrate with real APIs like Booking.com, Hotels.com, etc.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import random

from src.utils.logger import get_logger

logger = get_logger(__name__)


def search_hotels_api(
    location: str,
    check_in: str,
    check_out: str,
    guests: int = 2,
    rooms: int = 1
) -> Dict[str, Any]:
    """
    Search for available hotels.
    
    In production, this would call the Booking.com or Hotels.com API.
    Currently returns mock data for demonstration.
    
    Args:
        location: City or area to search
        check_in: Check-in date (YYYY-MM-DD)
        check_out: Check-out date (YYYY-MM-DD)
        guests: Number of guests
        rooms: Number of rooms
        
    Returns:
        Dictionary with hotel search results
    """
    logger.info(f"Searching hotels in {location}")
    
    # Mock hotel data by city
    hotel_templates = {
        "Paris": [
            {"name": "Hôtel Plaza Athénée", "style": "luxury", "base_price": 850, "stars": 5, "neighborhood": "Champs-Élysées"},
            {"name": "Le Pavillon de la Reine", "style": "boutique", "base_price": 450, "stars": 4.5, "neighborhood": "Le Marais"},
            {"name": "Hôtel des Grands Boulevards", "style": "boutique", "base_price": 280, "stars": 4, "neighborhood": "Grands Boulevards"},
            {"name": "citizenM Paris Gare de Lyon", "style": "modern", "base_price": 150, "stars": 4, "neighborhood": "Gare de Lyon"},
            {"name": "Generator Paris", "style": "hostel", "base_price": 45, "stars": 3, "neighborhood": "République"},
        ],
        "Tokyo": [
            {"name": "Park Hyatt Tokyo", "style": "luxury", "base_price": 700, "stars": 5, "neighborhood": "Shinjuku"},
            {"name": "Hoshinoya Tokyo", "style": "ryokan", "base_price": 550, "stars": 5, "neighborhood": "Otemachi"},
            {"name": "Shibuya Stream Excel Hotel Toky", "style": "modern", "base_price": 220, "stars": 4, "neighborhood": "Shibuya"},
            {"name": "Mitsui Garden Hotel Ginza", "style": "chain", "base_price": 180, "stars": 4, "neighborhood": "Ginza"},
            {"name": "Piece Hostel Sanjo", "style": "hostel", "base_price": 35, "stars": 3, "neighborhood": "Asakusa"},
        ],
        "default": [
            {"name": "Luxury Grand Hotel", "style": "luxury", "base_price": 500, "stars": 5, "neighborhood": "City Center"},
            {"name": "Boutique Art Hotel", "style": "boutique", "base_price": 250, "stars": 4, "neighborhood": "Arts District"},
            {"name": "Modern City Hotel", "style": "modern", "base_price": 150, "stars": 4, "neighborhood": "Downtown"},
            {"name": "Budget Comfort Inn", "style": "chain", "base_price": 80, "stars": 3, "neighborhood": "Near Transport"},
            {"name": "Traveler's Hostel", "style": "hostel", "base_price": 30, "stars": 2.5, "neighborhood": "Backpacker Zone"},
        ]
    }
    
    templates = hotel_templates.get(location, hotel_templates["default"])
    
    # Calculate number of nights
    try:
        check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d")
        nights = (check_out_date - check_in_date).days
    except:
        nights = 3  # Default
    
    hotels = []
    for template in templates:
        # Add some variation to pricing
        price_variation = 0.8 + random.random() * 0.4
        nightly_rate = round(template["base_price"] * price_variation, 2)
        
        hotel = {
            "id": f"HTL-{random.randint(10000, 99999)}",
            "name": template["name"],
            "location": location,
            "neighborhood": template["neighborhood"],
            "stars": template["stars"],
            "style": template["style"],
            "price_per_night": nightly_rate,
            "total_price": round(nightly_rate * nights * rooms, 2),
            "nights": nights,
            "rooms_available": random.randint(1, 10),
            "rating": round(3.5 + random.random() * 1.5, 1),
            "reviews_count": random.randint(50, 2000),
            "amenities": random.sample([
                "Free WiFi", "Breakfast included", "Pool", "Gym", 
                "Spa", "Restaurant", "Bar", "Room service",
                "Airport shuttle", "Parking", "Pet friendly", "Air conditioning"
            ], k=random.randint(4, 8)),
            "free_cancellation": random.random() > 0.3,
            "breakfast_included": random.random() > 0.5,
        }
        hotels.append(hotel)
    
    # Sort by rating
    hotels.sort(key=lambda x: x["rating"], reverse=True)
    
    return {
        "location": location,
        "check_in": check_in,
        "check_out": check_out,
        "nights": nights,
        "guests": guests,
        "rooms": rooms,
        "hotels": hotels,
        "total_results": len(hotels),
        "searched_at": datetime.utcnow().isoformat(),
    }


def get_hotel_details(hotel_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a hotel.
    
    Args:
        hotel_id: Hotel identifier
        
    Returns:
        Detailed hotel information
    """
    logger.info(f"Getting hotel details: {hotel_id}")
    
    return {
        "id": hotel_id,
        "description": "A beautiful hotel offering exceptional service and amenities in a prime location.",
        "room_types": [
            {
                "name": "Standard Room",
                "size_sqm": 25,
                "bed_type": "Queen",
                "max_occupancy": 2,
                "price": 180,
                "amenities": ["TV", "Mini-bar", "Safe", "AC"]
            },
            {
                "name": "Deluxe Room",
                "size_sqm": 35,
                "bed_type": "King",
                "max_occupancy": 2,
                "price": 250,
                "amenities": ["TV", "Mini-bar", "Safe", "AC", "City view", "Bathrobe"]
            },
            {
                "name": "Suite",
                "size_sqm": 55,
                "bed_type": "King",
                "max_occupancy": 3,
                "price": 450,
                "amenities": ["TV", "Mini-bar", "Safe", "AC", "City view", "Bathrobe", "Living area", "Jacuzzi"]
            }
        ],
        "check_in_time": "15:00",
        "check_out_time": "11:00",
        "policies": {
            "cancellation": "Free cancellation up to 48 hours before check-in",
            "children": "Children of all ages welcome",
            "pets": "Pets allowed on request",
            "smoking": "Non-smoking property"
        },
        "nearby": {
            "restaurants": 15,
            "attractions": 8,
            "public_transport": "2 min walk"
        },
        "photos": [
            "/images/hotel/exterior.jpg",
            "/images/hotel/lobby.jpg",
            "/images/hotel/room.jpg",
            "/images/hotel/bathroom.jpg"
        ]
    }


def compare_hotel_prices(
    location: str,
    check_in: str,
    check_out: str,
    hotel_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Compare hotel prices across different providers.
    
    Args:
        location: Location
        check_in: Check-in date
        check_out: Check-out date
        hotel_id: Specific hotel to compare (optional)
        
    Returns:
        Price comparison across providers
    """
    logger.info(f"Comparing hotel prices in {location}")
    
    providers = ["Booking.com", "Hotels.com", "Expedia", "Direct", "Kayak"]
    base_price = random.randint(150, 400)
    
    comparisons = []
    for provider in providers:
        variation = 0.9 + random.random() * 0.2
        comparisons.append({
            "provider": provider,
            "price": round(base_price * variation, 2),
            "includes_breakfast": random.random() > 0.5,
            "free_cancellation": random.random() > 0.3,
            "reward_points": provider in ["Hotels.com", "Expedia"]
        })
    
    comparisons.sort(key=lambda x: x["price"])
    
    return {
        "location": location,
        "check_in": check_in,
        "check_out": check_out,
        "hotel_id": hotel_id,
        "comparisons": comparisons,
        "best_deal": comparisons[0],
        "potential_savings": round(comparisons[-1]["price"] - comparisons[0]["price"], 2)
    }
