"""
Activity search tools for the Travel Agent Application.

This module provides functions for searching tours, activities, and experiences.
In production, these would integrate with APIs like Viator, GetYourGuide, etc.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import random

from src.utils.logger import get_logger

logger = get_logger(__name__)


def search_activities_api(
    location: str,
    category: str = "all",
    date: str = ""
) -> Dict[str, Any]:
    """
    Search for activities and experiences.
    
    In production, this would call the Viator or GetYourGuide API.
    Currently returns mock data for demonstration.
    
    Args:
        location: City or area to search
        category: Activity category (tours, food, adventure, culture, nature)
        date: Specific date (optional)
        
    Returns:
        Dictionary with activity search results
    """
    logger.info(f"Searching activities in {location}")
    
    # Mock activity data by city
    activity_templates = {
        "Paris": [
            {"name": "Skip-the-Line Eiffel Tower Tour", "category": "tours", "duration": 2, "price": 65, "rating": 4.8},
            {"name": "Louvre Museum Guided Tour", "category": "culture", "duration": 3, "price": 75, "rating": 4.9},
            {"name": "Seine River Dinner Cruise", "category": "food", "duration": 2.5, "price": 95, "rating": 4.7},
            {"name": "French Cooking Class", "category": "food", "duration": 3, "price": 120, "rating": 4.9},
            {"name": "Versailles Day Trip", "category": "tours", "duration": 8, "price": 85, "rating": 4.6},
            {"name": "Montmartre Walking Tour", "category": "tours", "duration": 2, "price": 25, "rating": 4.8},
            {"name": "Wine Tasting Experience", "category": "food", "duration": 2, "price": 55, "rating": 4.7},
            {"name": "Paris Bike Tour", "category": "adventure", "duration": 3, "price": 45, "rating": 4.8},
        ],
        "Tokyo": [
            {"name": "Tsukiji Market Food Tour", "category": "food", "duration": 3, "price": 80, "rating": 4.9},
            {"name": "Senso-ji Temple Walk", "category": "culture", "duration": 2, "price": 35, "rating": 4.7},
            {"name": "Sumo Wrestling Experience", "category": "culture", "duration": 4, "price": 120, "rating": 4.8},
            {"name": "Mt. Fuji Day Trip", "category": "nature", "duration": 10, "price": 95, "rating": 4.6},
            {"name": "Ramen Making Class", "category": "food", "duration": 2.5, "price": 75, "rating": 4.9},
            {"name": "Tokyo Night Tour", "category": "tours", "duration": 3, "price": 55, "rating": 4.7},
            {"name": "Traditional Tea Ceremony", "category": "culture", "duration": 1.5, "price": 45, "rating": 4.8},
            {"name": "Robot Restaurant Show", "category": "entertainment", "duration": 2, "price": 85, "rating": 4.3},
        ],
        "default": [
            {"name": "City Walking Tour", "category": "tours", "duration": 3, "price": 30, "rating": 4.6},
            {"name": "Local Food Experience", "category": "food", "duration": 3, "price": 65, "rating": 4.7},
            {"name": "Cultural Heritage Tour", "category": "culture", "duration": 4, "price": 55, "rating": 4.5},
            {"name": "Adventure Day Trip", "category": "adventure", "duration": 6, "price": 85, "rating": 4.6},
            {"name": "Cooking Class", "category": "food", "duration": 3, "price": 75, "rating": 4.8},
        ]
    }
    
    templates = activity_templates.get(location, activity_templates["default"])
    
    # Filter by category if specified
    if category != "all":
        templates = [t for t in templates if t["category"] == category]
    
    activities = []
    for template in templates:
        price_variation = 0.9 + random.random() * 0.2
        
        activity = {
            "id": f"ACT-{random.randint(10000, 99999)}",
            "name": template["name"],
            "location": location,
            "category": template["category"],
            "duration_hours": template["duration"],
            "price": round(template["price"] * price_variation, 2),
            "rating": template["rating"],
            "reviews_count": random.randint(100, 5000),
            "availability": random.choice(["Available", "Limited spots", "Selling fast"]),
            "highlights": random.sample([
                "Skip the line", "Small group", "Hotel pickup",
                "Expert guide", "All inclusive", "Photo opportunities",
                "Local experience", "Family friendly"
            ], k=random.randint(2, 4)),
            "languages": random.sample(["English", "French", "Spanish", "German", "Japanese", "Chinese"], k=random.randint(2, 4)),
            "cancellation": "Free cancellation up to 24 hours",
        }
        activities.append(activity)
    
    # Sort by rating
    activities.sort(key=lambda x: x["rating"], reverse=True)
    
    return {
        "location": location,
        "category": category,
        "date": date,
        "activities": activities,
        "total_results": len(activities),
        "searched_at": datetime.utcnow().isoformat(),
    }


def get_activity_details(activity_id: str) -> Dict[str, Any]:
    """
    Get detailed information about an activity.
    
    Args:
        activity_id: Activity identifier
        
    Returns:
        Detailed activity information
    """
    logger.info(f"Getting activity details: {activity_id}")
    
    return {
        "id": activity_id,
        "full_description": """Experience the best of the city with this highly-rated tour. 
Your expert local guide will take you through the most iconic landmarks while sharing 
fascinating stories and insider tips. Perfect for first-time visitors and returning 
travelers alike.""",
        "what_included": [
            "Professional English-speaking guide",
            "Skip-the-line entrance tickets",
            "Small group (max 12 people)",
            "Walking tour of highlights",
            "Headsets for clear audio"
        ],
        "what_not_included": [
            "Hotel pickup/drop-off",
            "Food and drinks",
            "Gratuities (optional)"
        ],
        "meeting_point": {
            "address": "Main entrance, steps near the ticket booth",
            "instructions": "Look for guide holding a red umbrella",
            "google_maps_link": "https://maps.google.com/?q=..."
        },
        "schedule": {
            "departure_times": ["09:00", "14:00", "18:00"],
            "duration": "3 hours",
            "days_available": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        },
        "requirements": {
            "minimum_age": 6,
            "fitness_level": "Moderate - involves walking",
            "what_to_bring": ["Comfortable shoes", "Weather-appropriate clothing", "Camera", "Water"]
        },
        "cancellation_policy": {
            "full_refund": "Up to 24 hours before",
            "no_refund": "Less than 24 hours before",
            "rescheduling": "Free rescheduling up to 24 hours before"
        },
        "reviews_summary": {
            "average_rating": 4.8,
            "total_reviews": 2543,
            "breakdown": {
                "5_star": 78,
                "4_star": 18,
                "3_star": 3,
                "2_star": 1,
                "1_star": 0
            },
            "recent_reviews": [
                {"rating": 5, "comment": "Amazing experience! Our guide was knowledgeable and fun.", "date": "2024-01-05"},
                {"rating": 5, "comment": "Skip-the-line tickets were so worth it!", "date": "2024-01-03"},
                {"rating": 4, "comment": "Great tour, just wish it was a bit longer.", "date": "2024-01-01"}
            ]
        }
    }
