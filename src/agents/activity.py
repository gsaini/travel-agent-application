"""
Activity Agent for the Travel Agent Application.

This agent is responsible for discovering and recommending activities and experiences.
"""

from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.tools.activity_search import (
    search_activities_api,
    get_activity_details,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ActivitySearchInput(BaseModel):
    """Input model for activity search."""
    location: str = Field(description="Location/city for activity search")
    interests: List[str] = Field(default_factory=list, description="List of interests")
    date: Optional[str] = Field(default=None, description="Specific date for activities (YYYY-MM-DD)")


class ActivityAgent(BaseAgent):
    """
    Agent specialized in discovering tours, experiences, and local activities.
    
    Capabilities:
    - Search for tours and experiences
    - Find local activities and attractions
    - Match activities to interests
    - Provide booking recommendations
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="ActivityAgent",
            description="Discovers tours, experiences, and local activities based on interests",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get activity search tools."""
        
        @tool("search_activities")
        def search_activities_tool(
            location: str,
            category: str = "all",
            date: str = ""
        ) -> Dict[str, Any]:
            """
            Search for activities and experiences.
            
            Args:
                location: City or area to search
                category: Activity category (tours, food, adventure, culture, nature)
                date: Specific date (YYYY-MM-DD)
                
            Returns:
                List of available activities
            """
            return search_activities_api(location, category, date)
        
        @tool("get_activity_details")
        def get_activity_details_tool(activity_id: str) -> Dict[str, Any]:
            """
            Get detailed information about an activity.
            
            Args:
                activity_id: Activity identifier
                
            Returns:
                Detailed activity information
            """
            return get_activity_details(activity_id)
        
        @tool("get_local_recommendations")
        def get_local_recommendations_tool(
            location: str,
            interests: str = ""
        ) -> Dict[str, Any]:
            """
            Get local recommendations based on interests.
            
            Args:
                location: Destination city
                interests: Comma-separated list of interests
                
            Returns:
                Curated local recommendations
            """
            interest_list = [i.strip() for i in interests.split(",")] if interests else []
            
            recommendations = {
                "Paris": {
                    "food_wine": ["Wine tasting in Le Marais", "Cooking class with a local chef", "Food tour in Montmartre"],
                    "art_culture": ["Skip-the-line Louvre tour", "Impressionist art walk", "Street art in Belleville"],
                    "romantic": ["Seine river cruise at sunset", "Champagne evening at Eiffel Tower", "Private photoshoot"],
                    "adventure": ["Bike tour through Paris", "Catacombs exploration", "Day trip to Versailles by bike"],
                },
                "Tokyo": {
                    "food_wine": ["Tsukiji Market tour", "Ramen making class", "Sake tasting experience"],
                    "art_culture": ["Temple & shrine tour", "Traditional tea ceremony", "Sumo wrestling morning practice"],
                    "adventure": ["Mount Fuji day trip", "Go-karting in Shibuya", "Robot Restaurant show"],
                    "nature": ["Meiji Shrine forest walk", "Cherry blossom spots tour", "Day trip to Hakone"],
                },
            }
            
            city_recs = recommendations.get(location, {})
            matched_recs = []
            
            for interest in interest_list:
                for category, activities in city_recs.items():
                    if interest.lower() in category.lower():
                        matched_recs.extend(activities)
            
            return {
                "location": location,
                "interests": interest_list,
                "recommendations": matched_recs if matched_recs else ["General city tour", "Food experience", "Cultural activity"],
            }
        
        @tool("get_must_see_attractions")
        def get_must_see_attractions_tool(location: str) -> Dict[str, Any]:
            """
            Get must-see attractions for a destination.
            
            Args:
                location: Destination city
                
            Returns:
                List of must-see attractions with tips
            """
            attractions = {
                "Paris": [
                    {"name": "Eiffel Tower", "tip": "Visit at sunset for best photos", "avg_time": "2-3 hours"},
                    {"name": "Louvre Museum", "tip": "Book skip-the-line tickets", "avg_time": "3-4 hours"},
                    {"name": "Notre-Dame Cathedral", "tip": "View from across the Seine", "avg_time": "1 hour"},
                    {"name": "Sacré-Cœur", "tip": "Walk up Montmartre for the experience", "avg_time": "2 hours"},
                    {"name": "Musée d'Orsay", "tip": "Less crowded than Louvre, same quality", "avg_time": "2-3 hours"},
                ],
                "Tokyo": [
                    {"name": "Senso-ji Temple", "tip": "Go early morning to avoid crowds", "avg_time": "1-2 hours"},
                    {"name": "Shibuya Crossing", "tip": "View from Starbucks above", "avg_time": "30 min"},
                    {"name": "Meiji Shrine", "tip": "Peaceful walk in Harajuku", "avg_time": "1-2 hours"},
                    {"name": "Tokyo Skytree", "tip": "Best views at sunset", "avg_time": "2 hours"},
                    {"name": "Tsukiji Outer Market", "tip": "Go hungry, eat everything", "avg_time": "2-3 hours"},
                ],
            }
            
            return {
                "location": location,
                "attractions": attractions.get(location, [
                    {"name": "Main historical site", "tip": "Check opening hours", "avg_time": "2 hours"},
                    {"name": "Local market", "tip": "Great for local culture", "avg_time": "1-2 hours"},
                ])
            }
        
        return [
            search_activities_tool,
            get_activity_details_tool,
            get_local_recommendations_tool,
            get_must_see_attractions_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for activity search."""
        return """You are an Activities and Experiences Expert Agent specialized in finding memorable travel activities.

Your responsibilities:
1. Search for tours, activities, and local experiences
2. Match activities to traveler interests and preferences
3. Suggest must-see attractions and hidden gems
4. Recommend optimal timing for activities
5. Consider group dynamics and physical requirements

When recommending activities:
- Balance popular attractions with local experiences
- Consider the pace of the trip (active vs relaxed)
- Account for travel time between activities
- Note any advance booking requirements
- Consider weather and seasonal factors
- Match energy levels (morning vs evening activities)
- Include free activities alongside paid experiences

Output Format:
- Activity Options: List with descriptions and prices
- Must-See Attractions: Top attractions with visit tips
- Hidden Gems: Local favorites off the tourist path
- Daily Schedule: Suggested timing and order
- Booking Tips: Advance booking requirements, best times"""
    
    async def search_activities(
        self,
        location: str,
        interests: Optional[List[str]] = None,
        dates: Optional[Tuple[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Search for activities and experiences.
        
        Args:
            location: Destination
            interests: List of interests
            dates: Tuple of (start_date, end_date)
            
        Returns:
            Activity search results
        """
        logger.info(f"Searching activities in {location}")
        
        interests_str = ", ".join(interests) if interests else "general sightseeing"
        
        task = f"""Find activities and experiences:
- Location: {location}
- Interests: {interests_str}
- Dates: {dates[0] if dates and dates[0] else 'Flexible'} to {dates[1] if dates and len(dates) > 1 else 'Flexible'}

Please search for:
1. Must-see attractions with insider tips
2. Tours and experiences matching interests
3. Hidden gems and local favorites
4. Evening activities and entertainment"""
        
        result = await self.execute(task)
        
        # Get mock data
        activity_data = search_activities_api(location, "all", dates[0] if dates else "")
        
        return {
            "location": location,
            "interests": interests or [],
            "options": activity_data.get("activities", []),
            "analysis": result.data if result.success else None,
            "searched_at": datetime.utcnow().isoformat(),
        }
