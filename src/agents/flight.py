"""
Flight Agent for the Travel Agent Application.

This agent is responsible for searching and comparing flight options.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.tools.flight_search import (
    search_flights_api,
    get_flight_details,
    compare_flight_prices,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FlightSearchInput(BaseModel):
    """Input model for flight search."""
    origin: str = Field(description="Origin airport code (e.g., JFK)")
    destination: str = Field(description="Destination airport code (e.g., CDG)")
    departure_date: str = Field(description="Departure date (YYYY-MM-DD)")
    return_date: Optional[str] = Field(default=None, description="Return date for round trip")
    passengers: int = Field(default=1, description="Number of passengers")


class FlightAgent(BaseAgent):
    """
    Agent specialized in searching and comparing flight options.
    
    Capabilities:
    - Search for flights across multiple airlines
    - Compare prices and schedules
    - Find optimal connections
    - Provide flight recommendations
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="FlightAgent",
            description="Searches for flights and compares options across airlines",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get flight search tools."""
        
        @tool("search_flights")
        def search_flights_tool(
            origin: str,
            destination: str,
            departure_date: str,
            return_date: str = "",
            passengers: int = 1
        ) -> Dict[str, Any]:
            """
            Search for available flights.
            
            Args:
                origin: Origin airport code (e.g., JFK, LAX)
                destination: Destination airport code (e.g., CDG, LHR)
                departure_date: Departure date (YYYY-MM-DD)
                return_date: Return date for round trip (optional)
                passengers: Number of passengers
                
            Returns:
                List of available flights with prices
            """
            return search_flights_api(
                origin=origin,
                destination=destination,
                departure_date=departure_date,
                return_date=return_date if return_date else None,
                passengers=passengers
            )
        
        @tool("get_flight_details")
        def get_flight_details_tool(flight_id: str) -> Dict[str, Any]:
            """
            Get detailed information about a specific flight.
            
            Args:
                flight_id: Flight identifier
                
            Returns:
                Detailed flight information including amenities, baggage
            """
            return get_flight_details(flight_id)
        
        @tool("compare_prices")
        def compare_prices_tool(
            origin: str,
            destination: str,
            departure_date: str,
            flexibility_days: int = 3
        ) -> Dict[str, Any]:
            """
            Compare prices across different dates.
            
            Args:
                origin: Origin airport code
                destination: Destination airport code
                departure_date: Target departure date
                flexibility_days: Days to check before/after target date
                
            Returns:
                Price comparison across dates
            """
            return compare_flight_prices(
                origin=origin,
                destination=destination,
                departure_date=departure_date,
                flexibility_days=flexibility_days
            )
        
        @tool("get_airport_info")
        def get_airport_info_tool(city: str) -> Dict[str, Any]:
            """
            Get airport information for a city.
            
            Args:
                city: City name
                
            Returns:
                Airport codes and information
            """
            airport_data = {
                "new york": [
                    {"code": "JFK", "name": "John F. Kennedy International"},
                    {"code": "LGA", "name": "LaGuardia"},
                    {"code": "EWR", "name": "Newark Liberty International"}
                ],
                "paris": [
                    {"code": "CDG", "name": "Charles de Gaulle"},
                    {"code": "ORY", "name": "Orly"}
                ],
                "london": [
                    {"code": "LHR", "name": "Heathrow"},
                    {"code": "LGW", "name": "Gatwick"},
                    {"code": "STN", "name": "Stansted"}
                ],
                "tokyo": [
                    {"code": "NRT", "name": "Narita International"},
                    {"code": "HND", "name": "Haneda"}
                ],
                "los angeles": [
                    {"code": "LAX", "name": "Los Angeles International"}
                ]
            }
            
            return {
                "city": city,
                "airports": airport_data.get(city.lower(), [{"code": "XXX", "name": "Search by city name"}])
            }
        
        return [
            search_flights_tool,
            get_flight_details_tool,
            compare_prices_tool,
            get_airport_info_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for flight search."""
        return """You are a Flight Search Expert Agent specialized in finding the best flight options.

Your responsibilities:
1. Search for available flights between destinations
2. Compare prices across different airlines and dates
3. Find optimal connections for multi-leg journeys
4. Identify the best value options based on price... comfort, and timing
5. Explain fare classes and included amenities

When searching for flights:
- Consider both direct and connecting flight options
- Factor in layover times and connection convenience
- Note baggage policies and included amenities
- Highlight any significant price differences
- Consider airport convenience and transfer times
- Flag any red eyes or inconvenient timing

Output Format:
- Flight Options: List of available flights with key details
- Price Comparison: Price breakdown and comparison
- Recommendation: Best option based on value/convenience
- Tips: Advice for booking and travel"""
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        passengers: int = 1,
        cabin_class: str = "economy"
    ) -> Dict[str, Any]:
        """
        Search for flights.
        
        Args:
            origin: Origin airport/city
            destination: Destination airport/city
            departure_date: Departure date
            return_date: Return date (optional)
            passengers: Number of passengers
            cabin_class: Cabin class preference
            
        Returns:
            Flight search results
        """
        logger.info(f"Searching flights: {origin} -> {destination}")
        
        task = f"""Find available flights:
- From: {origin}
- To: {destination}
- Departure: {departure_date}
- Return: {return_date or 'One-way'}
- Passengers: {passengers}
- Cabin Class: {cabin_class}

Please search for the best flight options and provide:
1. Top 3-5 flight options with prices
2. Direct vs connecting flight comparison
3. Price-value recommendations"""
        
        result = await self.execute(task)
        
        # Also get mock data for the response
        flight_data = search_flights_api(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )
        
        return {
            "origin": origin,
            "destination": destination,
            "departure_date": departure_date,
            "return_date": return_date,
            "passengers": passengers,
            "options": flight_data.get("flights", []),
            "analysis": result.data if result.success else None,
            "searched_at": datetime.utcnow().isoformat(),
        }
