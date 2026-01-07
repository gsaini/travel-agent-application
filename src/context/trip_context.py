"""
Trip Context management for the Travel Agent Application.

This module handles current trip planning context.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, date
from pydantic import BaseModel, Field


class TripContext:
    """
    Manages the context for the current trip being planned.
    
    Stores:
    - Trip parameters (destination, dates, travelers)
    - Selected options (flights, hotels, activities)
    - Budget and preferences
    - Planning state
    """
    
    def __init__(self):
        self.trip_id: Optional[str] = None
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        
        # Trip parameters
        self.destination: Optional[str] = None
        self.origin: str = "NYC"
        self.departure_date: Optional[str] = None
        self.return_date: Optional[str] = None
        self.travelers: int = 1
        self.trip_type: str = "leisure"
        
        # Budget
        self.total_budget: Optional[float] = None
        self.remaining_budget: Optional[float] = None
        self.currency: str = "USD"
        
        # Selected options
        self.selected_flight: Optional[Dict[str, Any]] = None
        self.selected_hotel: Optional[Dict[str, Any]] = None
        self.selected_activities: List[Dict[str, Any]] = []
        
        # Search results (cached)
        self.flight_options: List[Dict[str, Any]] = []
        self.hotel_options: List[Dict[str, Any]] = []
        self.activity_options: List[Dict[str, Any]] = []
        
        # Planning state
        self.state: str = "initial"  # initial, searching, selecting, reviewing, booked
        self.itinerary: Optional[Dict[str, Any]] = None
    
    def set_destination(self, destination: str, origin: str = None) -> None:
        """Set trip destination."""
        self.destination = destination
        if origin:
            self.origin = origin
        self.updated_at = datetime.utcnow()
    
    def set_dates(self, departure: str, return_date: str) -> None:
        """Set trip dates."""
        self.departure_date = departure
        self.return_date = return_date
        self.updated_at = datetime.utcnow()
    
    def get_duration_nights(self) -> int:
        """Calculate trip duration in nights."""
        if self.departure_date and self.return_date:
            try:
                dep = datetime.strptime(self.departure_date, "%Y-%m-%d")
                ret = datetime.strptime(self.return_date, "%Y-%m-%d")
                return (ret - dep).days
            except:
                pass
        return 0
    
    def set_budget(self, budget: float, currency: str = "USD") -> None:
        """Set trip budget."""
        self.total_budget = budget
        self.remaining_budget = budget
        self.currency = currency
        self.updated_at = datetime.utcnow()
    
    def select_flight(self, flight: Dict[str, Any]) -> None:
        """Select a flight option."""
        self.selected_flight = flight
        self._update_remaining_budget()
        self.updated_at = datetime.utcnow()
    
    def select_hotel(self, hotel: Dict[str, Any]) -> None:
        """Select a hotel option."""
        self.selected_hotel = hotel
        self._update_remaining_budget()
        self.updated_at = datetime.utcnow()
    
    def add_activity(self, activity: Dict[str, Any]) -> None:
        """Add an activity to the trip."""
        self.selected_activities.append(activity)
        self._update_remaining_budget()
        self.updated_at = datetime.utcnow()
    
    def remove_activity(self, activity_id: str) -> None:
        """Remove an activity from the trip."""
        self.selected_activities = [
            a for a in self.selected_activities 
            if a.get("id") != activity_id
        ]
        self._update_remaining_budget()
        self.updated_at = datetime.utcnow()
    
    def _update_remaining_budget(self) -> None:
        """Update remaining budget based on selections."""
        if self.total_budget is None:
            return
        
        spent = 0
        
        if self.selected_flight:
            spent += self.selected_flight.get("price", 0)
        
        if self.selected_hotel:
            spent += self.selected_hotel.get("total_price", 0)
        
        for activity in self.selected_activities:
            spent += activity.get("price", 0)
        
        self.remaining_budget = self.total_budget - spent
    
    def get_estimated_total(self) -> float:
        """Calculate total estimated cost."""
        total = 0
        
        if self.selected_flight:
            total += self.selected_flight.get("price", 0)
        
        if self.selected_hotel:
            total += self.selected_hotel.get("total_price", 0)
        
        for activity in self.selected_activities:
            total += activity.get("price", 0)
        
        return total
    
    def is_within_budget(self) -> bool:
        """Check if current selections are within budget."""
        if self.total_budget is None:
            return True
        return self.get_estimated_total() <= self.total_budget
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the current trip context."""
        return {
            "destination": self.destination,
            "origin": self.origin,
            "dates": {
                "departure": self.departure_date,
                "return": self.return_date,
                "nights": self.get_duration_nights()
            },
            "travelers": self.travelers,
            "trip_type": self.trip_type,
            "budget": {
                "total": self.total_budget,
                "remaining": self.remaining_budget,
                "spent": self.get_estimated_total(),
                "currency": self.currency
            },
            "selections": {
                "has_flight": self.selected_flight is not None,
                "has_hotel": self.selected_hotel is not None,
                "activities_count": len(self.selected_activities)
            },
            "state": self.state,
            "estimated_total": self.get_estimated_total()
        }
    
    def set_state(self, state: str) -> None:
        """Set the planning state."""
        valid_states = ["initial", "searching", "selecting", "reviewing", "booked"]
        if state in valid_states:
            self.state = state
            self.updated_at = datetime.utcnow()
    
    def cache_search_results(
        self,
        flights: List[Dict[str, Any]] = None,
        hotels: List[Dict[str, Any]] = None,
        activities: List[Dict[str, Any]] = None
    ) -> None:
        """Cache search results."""
        if flights is not None:
            self.flight_options = flights
        if hotels is not None:
            self.hotel_options = hotels
        if activities is not None:
            self.activity_options = activities
        self.updated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Export trip context as dictionary."""
        return {
            "trip_id": self.trip_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "destination": self.destination,
            "origin": self.origin,
            "departure_date": self.departure_date,
            "return_date": self.return_date,
            "travelers": self.travelers,
            "trip_type": self.trip_type,
            "budget": {
                "total": self.total_budget,
                "remaining": self.remaining_budget,
                "currency": self.currency
            },
            "selected_flight": self.selected_flight,
            "selected_hotel": self.selected_hotel,
            "selected_activities": self.selected_activities,
            "state": self.state,
            "itinerary": self.itinerary,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TripContext":
        """Create trip context from dictionary."""
        instance = cls()
        
        instance.trip_id = data.get("trip_id")
        instance.destination = data.get("destination")
        instance.origin = data.get("origin", "NYC")
        instance.departure_date = data.get("departure_date")
        instance.return_date = data.get("return_date")
        instance.travelers = data.get("travelers", 1)
        instance.trip_type = data.get("trip_type", "leisure")
        
        budget = data.get("budget", {})
        instance.total_budget = budget.get("total")
        instance.remaining_budget = budget.get("remaining")
        instance.currency = budget.get("currency", "USD")
        
        instance.selected_flight = data.get("selected_flight")
        instance.selected_hotel = data.get("selected_hotel")
        instance.selected_activities = data.get("selected_activities", [])
        instance.state = data.get("state", "initial")
        instance.itinerary = data.get("itinerary")
        
        if "created_at" in data:
            instance.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data:
            instance.updated_at = datetime.fromisoformat(data["updated_at"])
        
        return instance
