"""
Supervisor/Orchestrator Agent for the Travel Agent Application.

This is the main agent that coordinates all specialized agents and manages the workflow.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncio
from langchain_core.tools import BaseTool, tool
from src.agents.base import BaseAgent, AgentResult
from src.agents.planner import PlannerAgent
from src.agents.flight import FlightAgent
from src.agents.hotel import HotelAgent
from src.agents.activity import ActivityAgent
from src.agents.budget import BudgetAgent
from src.agents.booking import BookingAgent
from src.utils.logger import get_logger

logger = get_logger(__name__)


class SupervisorAgent(BaseAgent):
    """Main orchestrator that coordinates all specialized travel agents."""
    
    def __init__(self, user_id: Optional[str] = None, **kwargs):
        self.user_id = user_id
        
        # Initialize sub-agents
        self.planner = PlannerAgent()
        self.flight_agent = FlightAgent()
        self.hotel_agent = HotelAgent()
        self.activity_agent = ActivityAgent()
        self.budget_agent = BudgetAgent()
        self.booking_agent = BookingAgent()
        
        # Context storage for the current session
        self.session_context: Dict[str, Any] = {
            "user_id": user_id,
            "preferences": {},
            "current_trip": None,
            "conversation_history": [],
        }
        
        super().__init__(
            name="Supervisor",
            description="Coordinates all travel agents and manages the planning workflow",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get orchestration tools."""
        
        @tool("delegate_to_planner")
        def delegate_planner_tool(request: str) -> str:
            """Delegate trip planning task to the Planner Agent."""
            return f"Delegating trip planning request to PlannerAgent: {request}"
        
        @tool("delegate_to_flight_agent")
        def delegate_flight_tool(request: str) -> str:
            """Delegate flight search to the Flight Agent."""
            return f"Delegating flight search to FlightAgent: {request}"
        
        @tool("delegate_to_hotel_agent")
        def delegate_hotel_tool(request: str) -> str:
            """Delegate hotel search to the Hotel Agent."""
            return f"Delegating hotel search to HotelAgent: {request}"
        
        @tool("delegate_to_activity_agent")
        def delegate_activity_tool(request: str) -> str:
            """Delegate activity search to the Activity Agent."""
            return f"Delegating activity search to ActivityAgent: {request}"
        
        @tool("delegate_to_budget_agent")
        def delegate_budget_tool(request: str) -> str:
            """Delegate budget optimization to the Budget Agent."""
            return f"Delegating budget optimization to BudgetAgent: {request}"
        
        @tool("coordinate_travel_plan")
        def coordinate_plan_tool(destination: str, requirements: str) -> str:
            """Coordinate a complete travel plan across all agents."""
            return f"Coordinating travel plan to {destination} with: {requirements}"
        
        return [
            delegate_planner_tool, 
            delegate_flight_tool, 
            delegate_hotel_tool,
            delegate_activity_tool,
            delegate_budget_tool,
            coordinate_plan_tool
        ]
    
    def _get_system_prompt(self) -> str:
        return """You are the Travel Supervisor Agent, the central coordinator for personalized travel planning.

Your role:
1. Understand customer travel requirements and preferences
2. Decompose complex travel requests into sub-tasks
3. Delegate tasks to specialized agents
4. Aggregate results and create cohesive travel packages
5. Maintain context across conversations
6. Provide personalized recommendations

Available agents:
- PlannerAgent: Creates overall trip plans and itineraries
- FlightAgent: Searches for flights and compares options
- HotelAgent: Finds and recommends accommodations
- ActivityAgent: Discovers tours, experiences, and activities
- BudgetAgent: Optimizes travel packages within budget constraints
- BookingAgent: Handles reservations and confirmations

Interaction style:
- Be warm, helpful, and enthusiastic about travel
- Ask clarifying questions when needed
- Remember user preferences from the conversation
- Provide detailed options with clear comparisons
- Always consider the user's budget and preferences"""
    
    async def plan_trip(
        self,
        destination: str,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a comprehensive trip plan."""
        logger.info(f"Planning trip to {destination}")
        start_time = datetime.utcnow()
        
        results = {
            "destination": destination,
            "preferences": preferences,
            "started_at": start_time.isoformat(),
        }
        
        try:
            # Step 1: Create trip plan
            plan_result = await self.planner.create_trip_plan(
                destination=destination,
                preferences=preferences
            )
            results["plan"] = plan_result
            
            # Step 2: Search for flights, hotels, and activities in parallel
            tasks = [
                self.flight_agent.search_flights(
                    origin=preferences.get("origin", "NYC"),
                    destination=destination,
                    departure_date=preferences.get("departure_date"),
                    return_date=preferences.get("return_date"),
                    passengers=preferences.get("passengers", 1)
                ),
                self.hotel_agent.search_hotels(
                    location=destination,
                    check_in=preferences.get("departure_date"),
                    check_out=preferences.get("return_date"),
                    guests=preferences.get("passengers", 1),
                    preferences=preferences.get("hotel_preferences", {})
                ),
                self.activity_agent.search_activities(
                    location=destination,
                    interests=preferences.get("interests", []),
                    dates=(preferences.get("departure_date"), preferences.get("return_date"))
                ),
            ]
            
            search_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            results["flights"] = search_results[0] if not isinstance(search_results[0], Exception) else {"error": str(search_results[0])}
            results["hotels"] = search_results[1] if not isinstance(search_results[1], Exception) else {"error": str(search_results[1])}
            results["activities"] = search_results[2] if not isinstance(search_results[2], Exception) else {"error": str(search_results[2])}
            
            # Step 3: Optimize within budget
            if preferences.get("budget"):
                budget_result = await self.budget_agent.optimize_package(
                    budget=preferences["budget"],
                    flights=results.get("flights", {}).get("options", []),
                    hotels=results.get("hotels", {}).get("options", []),
                    activities=results.get("activities", {}).get("options", [])
                )
                results["optimized_package"] = budget_result
            
            results["completed_at"] = datetime.utcnow().isoformat()
            results["success"] = True
            
        except Exception as e:
            logger.error(f"Trip planning failed: {e}")
            results["error"] = str(e)
            results["success"] = False
        
        return results
    
    def update_context(self, key: str, value: Any) -> None:
        """Update session context."""
        self.session_context[key] = value
    
    def get_context(self, key: str) -> Any:
        """Get value from session context."""
        return self.session_context.get(key)


class TravelAgent:
    """High-level interface for travel planning and chat interactions."""
    
    def __init__(self, user_id: Optional[str] = None):
        self.user_id = user_id
        self.supervisor = SupervisorAgent(user_id=user_id)
        self.conversation_history: List[Dict[str, str]] = []
    
    def chat(self, message: str) -> Dict[str, Any]:
        """
        Process a chat message from the user.
        
        Args:
            message: User's message
            
        Returns:
            Response dictionary with message and optional data
        """
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": message,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Execute through supervisor
        result = self.supervisor.execute_sync(
            task=message,
            context={
                "user_id": self.user_id,
                "conversation_history": self.conversation_history[-10:],  # Last 10 messages
                "preferences": self.supervisor.session_context.get("preferences", {})
            }
        )
        
        response_text = result.data.get("output", "I'm here to help plan your perfect trip!")
        
        # Add agent response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return {
            "message": response_text,
            "success": result.success,
            "data": result.data,
        }
    
    def plan_trip(
        self,
        destination: str,
        departure_date: str,
        return_date: str,
        origin: str = "NYC",
        passengers: int = 1,
        budget: Optional[float] = None,
        interests: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Plan a complete trip.
        
        Args:
            destination: Destination city/country
            departure_date: Departure date (YYYY-MM-DD)
            return_date: Return date (YYYY-MM-DD)
            origin: Origin city/airport code
            passengers: Number of travelers
            budget: Total budget (optional)
            interests: List of interests (optional)
            **kwargs: Additional preferences
            
        Returns:
            Complete trip plan with options
        """
        preferences = {
            "origin": origin,
            "departure_date": departure_date,
            "return_date": return_date,
            "passengers": passengers,
            "budget": budget,
            "interests": interests or [],
            **kwargs
        }
        
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(
            self.supervisor.plan_trip(destination, preferences)
        )
    
    def get_recommendations(self, trip_type: str) -> Dict[str, Any]:
        """Get destination recommendations based on trip type."""
        recommendations = {
            "romantic": ["Paris", "Venice", "Santorini", "Bali", "Maldives"],
            "adventure": ["New Zealand", "Costa Rica", "Iceland", "Peru", "Nepal"],
            "beach": ["Maldives", "Bahamas", "Bora Bora", "Phuket", "Cancun"],
            "cultural": ["Rome", "Kyoto", "Cairo", "Athens", "Barcelona"],
            "family": ["Orlando", "San Diego", "Hawaii", "London", "Singapore"],
        }
        
        return {
            "trip_type": trip_type,
            "destinations": recommendations.get(trip_type, recommendations["beach"]),
            "message": f"Here are our top picks for a {trip_type} getaway!"
        }
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the full conversation history."""
        return self.conversation_history
    
    def clear_conversation(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []
        self.supervisor.reset()
