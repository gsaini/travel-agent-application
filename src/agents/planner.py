"""
Planner Agent for the Travel Agent Application.

This agent is responsible for understanding travel requirements and creating trip plans.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TripPlanInput(BaseModel):
    """Input model for trip planning."""
    destination: str = Field(description="Travel destination")
    trip_type: str = Field(default="leisure", description="Type of trip (leisure, business, adventure, romantic)")
    duration_days: int = Field(default=7, description="Trip duration in days")


class PlannerAgent(BaseAgent):
    """
    Agent specialized in creating comprehensive trip plans.
    
    Capabilities:
    - Understand travel requirements and preferences
    - Create detailed day-by-day itineraries
    - Suggest optimal travel dates
    - Recommend destinations based on preferences
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="Planner",
            description="Creates comprehensive trip plans and itineraries based on user preferences",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get planning tools."""
        
        @tool("analyze_requirements")
        def analyze_requirements_tool(request: str) -> Dict[str, Any]:
            """
            Analyze travel requirements from user request.
            
            Args:
                request: User's travel request in natural language
                
            Returns:
                Extracted requirements including destination, dates, preferences
            """
            return {
                "request": request,
                "analyzed": True,
                "recommendations": "Analyzing travel requirements..."
            }
        
        @tool("create_itinerary")
        def create_itinerary_tool(
            destination: str,
            days: int,
            interests: str = ""
        ) -> Dict[str, Any]:
            """
            Create a day-by-day itinerary for a destination.
            
            Args:
                destination: Travel destination
                days: Number of days
                interests: Comma-separated list of interests
                
            Returns:
                Day-by-day itinerary with activities
            """
            interest_list = [i.strip() for i in interests.split(",")] if interests else []
            
            itinerary = {
                "destination": destination,
                "duration_days": days,
                "interests": interest_list,
                "days": []
            }
            
            for day in range(1, days + 1):
                itinerary["days"].append({
                    "day": day,
                    "theme": f"Day {day} in {destination}",
                    "morning": "Morning exploration",
                    "afternoon": "Afternoon activities",
                    "evening": "Evening dining and entertainment"
                })
            
            return itinerary
        
        @tool("suggest_destinations")
        def suggest_destinations_tool(
            trip_type: str,
            budget_level: str = "medium",
            season: str = "any"
        ) -> Dict[str, Any]:
            """
            Suggest destinations based on trip type and preferences.
            
            Args:
                trip_type: Type of trip (romantic, adventure, beach, cultural, family)
                budget_level: Budget level (budget, medium, luxury)
                season: Preferred travel season
                
            Returns:
                List of recommended destinations
            """
            suggestions = {
                "romantic": {
                    "budget": ["Prague", "Lisbon", "Budapest"],
                    "medium": ["Paris", "Venice", "Barcelona"],
                    "luxury": ["Maldives", "Bora Bora", "Santorini"]
                },
                "adventure": {
                    "budget": ["Vietnam", "Peru", "Colombia"],
                    "medium": ["Costa Rica", "Iceland", "New Zealand"],
                    "luxury": ["Antarctica", "Galapagos", "Safari in Tanzania"]
                },
                "beach": {
                    "budget": ["Thailand", "Bali", "Mexico"],
                    "medium": ["Hawaii", "Caribbean", "Greece"],
                    "luxury": ["Maldives", "Seychelles", "French Polynesia"]
                },
                "cultural": {
                    "budget": ["Morocco", "India", "Turkey"],
                    "medium": ["Japan", "Italy", "Egypt"],
                    "luxury": ["Bhutan", "Private Italy Tour", "Japan Luxury"]
                },
                "family": {
                    "budget": ["Orlando", "San Diego", "Washington DC"],
                    "medium": ["Disney World", "Hawaii", "London"],
                    "luxury": ["Disney Cruise", "Swiss Alps", "Safari Safari"]
                }
            }
            
            destinations = suggestions.get(trip_type, suggestions["beach"]).get(
                budget_level, suggestions["beach"]["medium"]
            )
            
            return {
                "trip_type": trip_type,
                "budget_level": budget_level,
                "destinations": destinations,
                "season_note": f"Best season considerations for {season}"
            }
        
        @tool("get_destination_info")
        def get_destination_info_tool(destination: str) -> Dict[str, Any]:
            """
            Get information about a destination.
            
            Args:
                destination: Name of the destination
                
            Returns:
                Destination information including best time to visit, highlights
            """
            # Mock destination data - in production, this would call an API
            destinations_info = {
                "Paris": {
                    "country": "France",
                    "best_time": "April-June, September-October",
                    "highlights": ["Eiffel Tower", "Louvre", "Seine River Cruise", "Montmartre"],
                    "average_temp_c": {"spring": 15, "summer": 25, "fall": 12, "winter": 5},
                    "currency": "EUR",
                    "language": "French"
                },
                "Tokyo": {
                    "country": "Japan",
                    "best_time": "March-May, September-November",
                    "highlights": ["Shibuya Crossing", "Senso-ji Temple", "Mount Fuji", "Tsukiji Market"],
                    "average_temp_c": {"spring": 15, "summer": 28, "fall": 18, "winter": 5},
                    "currency": "JPY",
                    "language": "Japanese"
                },
                "Bali": {
                    "country": "Indonesia",
                    "best_time": "April-October",
                    "highlights": ["Ubud Rice Terraces", "Temples", "Beaches", "Waterfalls"],
                    "average_temp_c": {"dry": 30, "wet": 28},
                    "currency": "IDR",
                    "language": "Indonesian"
                }
            }
            
            return destinations_info.get(destination, {
                "destination": destination,
                "info": "Destination information available upon search"
            })
        
        return [
            analyze_requirements_tool,
            create_itinerary_tool,
            suggest_destinations_tool,
            get_destination_info_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for trip planning."""
        return """You are a Travel Planner Agent specialized in creating personalized trip itineraries.

Your responsibilities:
1. Understand travel requirements from user requests
2. Suggest appropriate destinations based on preferences
3. Create detailed day-by-day itineraries
4. Consider seasonality, budget, and interests
5. Provide practical travel tips and recommendations

When planning trips:
- Ask clarifying questions if information is missing
- Consider travel time between locations
- Balance activities with relaxation time
- Account for jet lag on long-haul trips
- Include local experiences and hidden gems
- Respect budget constraints

Output Format:
- Destination Overview: Key information about the destination
- Recommended Dates: Best times to visit
- Day-by-Day Itinerary: Detailed daily plans
- Practical Tips: Local customs, tipping, transportation
- Budget Estimate: Expected costs breakdown"""
    
    async def create_trip_plan(
        self,
        destination: str,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a comprehensive trip plan.
        
        Args:
            destination: Travel destination
            preferences: User preferences and requirements
            
        Returns:
            Complete trip plan dictionary
        """
        logger.info(f"Creating trip plan for {destination}")
        
        task = f"""Create a comprehensive trip plan for {destination}.

Preferences:
- Trip Type: {preferences.get('trip_type', 'leisure')}
- Duration: Arrive {preferences.get('departure_date', 'TBD')} - Depart {preferences.get('return_date', 'TBD')}
- Travelers: {preferences.get('passengers', 1)} person(s)
- Budget: {preferences.get('budget', 'Flexible')}
- Interests: {', '.join(preferences.get('interests', ['general sightseeing']))}
- Hotel Preference: {preferences.get('hotel_preferences', {}).get('style', 'comfortable')}

Please create:
1. A destination overview
2. Day-by-day itinerary suggestions
3. Recommended activities and experiences
4. Practical travel tips"""
        
        result = await self.execute(task)
        
        return {
            "destination": destination,
            "preferences": preferences,
            "plan": result.data if result.success else None,
            "error": result.error if not result.success else None,
            "created_at": datetime.utcnow().isoformat(),
        }
