"""
User Profile management for the Travel Agent Application.

This module handles user preferences and travel history.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class TravelPreferences(BaseModel):
    """User's travel preferences."""
    
    preferred_airlines: List[str] = Field(default_factory=list)
    preferred_hotel_chains: List[str] = Field(default_factory=list)
    cabin_class: str = "economy"
    hotel_style: str = "moderate"  # budget, moderate, luxury
    seat_preference: str = "window"
    meal_preference: Optional[str] = None
    accessibility_needs: Optional[str] = None
    travel_style: str = "balanced"  # relaxed, balanced, active
    interests: List[str] = Field(default_factory=list)


class UserProfile:
    """
    Manages user profile and preferences.
    
    Stores:
    - Personal information
    - Travel preferences
    - Past trip history
    - Loyalty programs
    """
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        
        # Profile data
        self.personal_info: Dict[str, Any] = {}
        self.preferences = TravelPreferences()
        self.loyalty_programs: List[Dict[str, str]] = []
        self.trip_history: List[Dict[str, Any]] = []
        self.saved_destinations: List[str] = []
    
    def set_personal_info(
        self,
        name: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        nationality: Optional[str] = None,
        home_airport: Optional[str] = None,
    ) -> None:
        """Update personal information."""
        if name:
            self.personal_info["name"] = name
        if email:
            self.personal_info["email"] = email
        if phone:
            self.personal_info["phone"] = phone
        if nationality:
            self.personal_info["nationality"] = nationality
        if home_airport:
            self.personal_info["home_airport"] = home_airport
        
        self.updated_at = datetime.utcnow()
    
    def update_preferences(self, **kwargs) -> None:
        """Update travel preferences."""
        for key, value in kwargs.items():
            if hasattr(self.preferences, key):
                setattr(self.preferences, key, value)
        self.updated_at = datetime.utcnow()
    
    def add_interest(self, interest: str) -> None:
        """Add a travel interest."""
        if interest not in self.preferences.interests:
            self.preferences.interests.append(interest)
            self.updated_at = datetime.utcnow()
    
    def remove_interest(self, interest: str) -> None:
        """Remove a travel interest."""
        if interest in self.preferences.interests:
            self.preferences.interests.remove(interest)
            self.updated_at = datetime.utcnow()
    
    def add_loyalty_program(self, program_name: str, member_id: str) -> None:
        """Add a loyalty program membership."""
        self.loyalty_programs.append({
            "program": program_name,
            "member_id": member_id,
            "added_at": datetime.utcnow().isoformat()
        })
        self.updated_at = datetime.utcnow()
    
    def add_trip_to_history(self, trip: Dict[str, Any]) -> None:
        """Add a completed trip to history."""
        trip["completed_at"] = datetime.utcnow().isoformat()
        self.trip_history.append(trip)
        self.updated_at = datetime.utcnow()
    
    def save_destination(self, destination: str) -> None:
        """Save a destination to favorites."""
        if destination not in self.saved_destinations:
            self.saved_destinations.append(destination)
            self.updated_at = datetime.utcnow()
    
    def get_home_airport(self) -> str:
        """Get user's home airport."""
        return self.personal_info.get("home_airport", "NYC")
    
    def get_past_destinations(self) -> List[str]:
        """Get list of destinations from trip history."""
        return [trip.get("destination") for trip in self.trip_history if trip.get("destination")]
    
    def get_profile_summary(self) -> Dict[str, Any]:
        """Get a summary of the user profile."""
        return {
            "user_id": self.user_id,
            "name": self.personal_info.get("name"),
            "home_airport": self.get_home_airport(),
            "preferences": {
                "travel_style": self.preferences.travel_style,
                "cabin_class": self.preferences.cabin_class,
                "hotel_style": self.preferences.hotel_style,
                "interests": self.preferences.interests[:5],
            },
            "trips_count": len(self.trip_history),
            "saved_destinations": self.saved_destinations[:5],
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Export profile as dictionary."""
        return {
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "personal_info": self.personal_info,
            "preferences": self.preferences.model_dump(),
            "loyalty_programs": self.loyalty_programs,
            "trip_history": self.trip_history,
            "saved_destinations": self.saved_destinations,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserProfile":
        """Create profile from dictionary."""
        instance = cls(user_id=data["user_id"])
        instance.personal_info = data.get("personal_info", {})
        instance.preferences = TravelPreferences(**data.get("preferences", {}))
        instance.loyalty_programs = data.get("loyalty_programs", [])
        instance.trip_history = data.get("trip_history", [])
        instance.saved_destinations = data.get("saved_destinations", [])
        
        if "created_at" in data:
            instance.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data:
            instance.updated_at = datetime.fromisoformat(data["updated_at"])
        
        return instance
