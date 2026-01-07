"""
Hotel Agent for the Travel Agent Application.

This agent is responsible for searching and recommending accommodations.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.tools.hotel_search import (
    search_hotels_api,
    get_hotel_details,
    compare_hotel_prices,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class HotelSearchInput(BaseModel):
    """Input model for hotel search."""
    location: str = Field(description="Location/city for hotel search")
    check_in: str = Field(description="Check-in date (YYYY-MM-DD)")
    check_out: str = Field(description="Check-out date (YYYY-MM-DD)")
    guests: int = Field(default=2, description="Number of guests")
    rooms: int = Field(default=1, description="Number of rooms")


class HotelAgent(BaseAgent):
    """
    Agent specialized in searching and recommending accommodations.
    
    Capabilities:
    - Search for hotels, resorts, and vacation rentals
    - Compare prices and amenities
    - Match preferences for style and location
    - Provide booking recommendations
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="HotelAgent",
            description="Searches for accommodations and provides personalized recommendations",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get hotel search tools."""
        
        @tool("search_hotels")
        def search_hotels_tool(
            location: str,
            check_in: str,
            check_out: str,
            guests: int = 2,
            rooms: int = 1
        ) -> Dict[str, Any]:
            """
            Search for available hotels.
            
            Args:
                location: City or area to search
                check_in: Check-in date (YYYY-MM-DD)
                check_out: Check-out date (YYYY-MM-DD)
                guests: Number of guests
                rooms: Number of rooms needed
                
            Returns:
                List of available hotels with prices and ratings
            """
            return search_hotels_api(
                location=location,
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                rooms=rooms
            )
        
        @tool("get_hotel_details")
        def get_hotel_details_tool(hotel_id: str) -> Dict[str, Any]:
            """
            Get detailed information about a hotel.
            
            Args:
                hotel_id: Hotel identifier
                
            Returns:
                Detailed hotel information including amenities, reviews
            """
            return get_hotel_details(hotel_id)
        
        @tool("filter_by_preferences")
        def filter_by_preferences_tool(
            location: str,
            style: str = "any",
            min_rating: float = 4.0,
            max_price: float = 500
        ) -> Dict[str, Any]:
            """
            Filter hotels by preferences.
            
            Args:
                location: Location to search
                style: Hotel style (boutique, chain, resort, hostel)
                min_rating: Minimum star/review rating
                max_price: Maximum price per night
                
            Returns:
                Filtered list of hotels matching preferences
            """
            return {
                "location": location,
                "filters": {
                    "style": style,
                    "min_rating": min_rating,
                    "max_price": max_price
                },
                "message": "Filtering hotels by preferences..."
            }
        
        @tool("compare_neighborhoods")
        def compare_neighborhoods_tool(city: str) -> Dict[str, Any]:
            """
            Compare neighborhoods in a city for accommodation.
            
            Args:
                city: City name
                
            Returns:
                Neighborhood comparison with pros/cons
            """
            neighborhoods = {
                "Paris": {
                    "Le Marais": {"pros": ["Central", "Historic", "Trendy"], "cons": ["Expensive", "Crowded"], "avg_price": 250},
                    "Montmartre": {"pros": ["Artistic", "Romantic views", "Charming"], "cons": ["Hilly", "Tourist traps"], "avg_price": 180},
                    "Saint-Germain": {"pros": ["Elegant", "Great cafes", "Left Bank charm"], "cons": ["Very expensive"], "avg_price": 350},
                    "Bastille": {"pros": ["Nightlife", "Central", "Good value"], "cons": ["Less scenic"], "avg_price": 150}
                },
                "Tokyo": {
                    "Shinjuku": {"pros": ["Transport hub", "Entertainment", "Shopping"], "cons": ["Crowded", "Noisy"], "avg_price": 180},
                    "Shibuya": {"pros": ["Trendy", "Youth culture", "Nightlife"], "cons": ["Very busy"], "avg_price": 200},
                    "Asakusa": {"pros": ["Traditional", "Temples", "Budget-friendly"], "cons": ["Far from center"], "avg_price": 120},
                    "Ginza": {"pros": ["Upscale", "Shopping", "Dining"], "cons": ["Expensive"], "avg_price": 300}
                }
            }
            
            return {
                "city": city,
                "neighborhoods": neighborhoods.get(city, {"Central": {"pros": ["Convenient"], "cons": ["May be busy"], "avg_price": 150}})
            }
        
        return [
            search_hotels_tool,
            get_hotel_details_tool,
            filter_by_preferences_tool,
            compare_neighborhoods_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for hotel search."""
        return """You are a Hotel and Accommodation Expert Agent specialized in finding perfect stays.

Your responsibilities:
1. Search for hotels, resorts, and vacation rentals
2. Compare prices, locations, and amenities
3. Match accommodations to traveler preferences
4. Provide neighborhood and location guidance
5. Explain room types and included services

When recommending accommodations:
- Consider location convenience (proximity to attractions, transport)
- Match the style to the trip type (romantic boutique vs family resort)
- Factor in included amenities (breakfast, parking, wifi)
- Note cancellation policies and booking flexibility
- Highlight any unique features or experiences
- Consider reviews and ratings carefully

Output Format:
- Accommodation Options: List with key details and prices
- Location Analysis: Neighborhood pros and cons
- Recommendation: Best match for stated preferences
- Booking Tips: Best time to book, price alerts"""
    
    async def search_hotels(
        self,
        location: str,
        check_in: str,
        check_out: str,
        guests: int = 2,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Search for hotels.
        
        Args:
            location: Location/destination
            check_in: Check-in date
            check_out: Check-out date
            guests: Number of guests
            preferences: Hotel preferences (style, amenities, etc.)
            
        Returns:
            Hotel search results
        """
        logger.info(f"Searching hotels in {location}")
        
        prefs = preferences or {}
        
        task = f"""Find accommodation options:
- Location: {location}
- Check-in: {check_in}
- Check-out: {check_out}
- Guests: {guests}
- Style preference: {prefs.get('style', 'any')}
- Budget range: {prefs.get('budget', 'moderate')}
- Must-have amenities: {prefs.get('amenities', 'standard')}

Please search for the best hotel options and provide:
1. Top 5 recommended hotels with prices
2. Location and neighborhood context
3. Value-for-money assessment"""
        
        result = await self.execute(task)
        
        # Get mock data
        hotel_data = search_hotels_api(
            location=location,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            rooms=1
        )
        
        return {
            "location": location,
            "check_in": check_in,
            "check_out": check_out,
            "guests": guests,
            "options": hotel_data.get("hotels", []),
            "analysis": result.data if result.success else None,
            "searched_at": datetime.utcnow().isoformat(),
        }
