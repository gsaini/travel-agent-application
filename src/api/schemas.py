"""
API request/response schemas for the Travel Agent Application.
"""

from datetime import datetime, date
from typing import Any, Dict, List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class TripType(str, Enum):
    """Types of trips available."""
    LEISURE = "leisure"
    ROMANTIC = "romantic"
    ADVENTURE = "adventure"
    FAMILY = "family"
    BUSINESS = "business"
    CULTURAL = "cultural"
    BEACH = "beach"


class CabinClass(str, Enum):
    """Flight cabin classes."""
    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"


class ChatRequest(BaseModel):
    """Request for chat interaction."""
    message: str = Field(..., description="User's message", min_length=1)
    user_id: Optional[str] = Field(default=None, description="Optional user identifier")
    session_id: Optional[str] = Field(default=None, description="Optional session identifier")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "I want to plan a romantic trip to Paris for next month",
                "user_id": "user_123"
            }
        }


class ChatResponse(BaseModel):
    """Response from chat interaction."""
    message: str
    session_id: Optional[str] = None
    suggestions: Optional[List[str]] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class FlightSearchRequest(BaseModel):
    """Request for flight search."""
    origin: str = Field(..., description="Origin airport code", min_length=3, max_length=3)
    destination: str = Field(..., description="Destination airport code", min_length=3, max_length=3)
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    return_date: Optional[str] = Field(default=None, description="Return date for round trip")
    passengers: int = Field(default=1, ge=1, le=9)
    cabin_class: CabinClass = Field(default=CabinClass.ECONOMY)
    
    class Config:
        json_schema_extra = {
            "example": {
                "origin": "JFK",
                "destination": "CDG",
                "departure_date": "2024-06-15",
                "return_date": "2024-06-22",
                "passengers": 2,
                "cabin_class": "economy"
            }
        }


class FlightSearchResponse(BaseModel):
    """Response containing flight search results."""
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str]
    passengers: int
    flights: List[Dict[str, Any]]
    total_results: int
    searched_at: datetime


class HotelSearchRequest(BaseModel):
    """Request for hotel search."""
    location: str = Field(..., description="City or area to search")
    check_in: str = Field(..., description="Check-in date (YYYY-MM-DD)")
    check_out: str = Field(..., description="Check-out date (YYYY-MM-DD)")
    guests: int = Field(default=2, ge=1, le=10)
    rooms: int = Field(default=1, ge=1, le=5)
    hotel_style: Optional[str] = Field(default=None, description="Preferred hotel style")
    max_price: Optional[float] = Field(default=None, description="Maximum price per night")
    
    class Config:
        json_schema_extra = {
            "example": {
                "location": "Paris",
                "check_in": "2024-06-15",
                "check_out": "2024-06-22",
                "guests": 2,
                "rooms": 1,
                "hotel_style": "boutique"
            }
        }


class HotelSearchResponse(BaseModel):
    """Response containing hotel search results."""
    location: str
    check_in: str
    check_out: str
    nights: int
    guests: int
    hotels: List[Dict[str, Any]]
    total_results: int
    searched_at: datetime


class ActivitySearchRequest(BaseModel):
    """Request for activity search."""
    location: str = Field(..., description="City or area to search")
    category: Optional[str] = Field(default="all", description="Activity category")
    date: Optional[str] = Field(default=None, description="Specific date (YYYY-MM-DD)")
    interests: Optional[List[str]] = Field(default=None, description="List of interests")
    
    class Config:
        json_schema_extra = {
            "example": {
                "location": "Paris",
                "category": "food",
                "interests": ["wine", "cooking"]
            }
        }


class ActivitySearchResponse(BaseModel):
    """Response containing activity search results."""
    location: str
    category: str
    activities: List[Dict[str, Any]]
    total_results: int
    searched_at: datetime


class TripPlanRequest(BaseModel):
    """Request for trip planning."""
    destination: str = Field(..., description="Travel destination")
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    return_date: str = Field(..., description="Return date (YYYY-MM-DD)")
    origin: str = Field(default="NYC", description="Origin city/airport")
    travelers: int = Field(default=1, ge=1, le=10)
    budget: Optional[float] = Field(default=None, description="Total trip budget")
    trip_type: TripType = Field(default=TripType.LEISURE)
    interests: Optional[List[str]] = Field(default=None)
    
    class Config:
        json_schema_extra = {
            "example": {
                "destination": "Paris",
                "departure_date": "2024-06-15",
                "return_date": "2024-06-22",
                "origin": "NYC",
                "travelers": 2,
                "budget": 5000,
                "trip_type": "romantic",
                "interests": ["wine", "art", "food"]
            }
        }


class TripPlanResponse(BaseModel):
    """Response containing trip plan."""
    destination: str
    trip_type: str
    dates: Dict[str, str]
    travelers: int
    budget: Optional[float]
    plan: Optional[Dict[str, Any]]
    flights: Optional[List[Dict[str, Any]]]
    hotels: Optional[List[Dict[str, Any]]]
    activities: Optional[List[Dict[str, Any]]]
    estimated_cost: Optional[float]
    created_at: datetime


class BookingRequest(BaseModel):
    """Request for making a booking."""
    booking_type: str = Field(..., description="Type: flight, hotel, or activity")
    item_id: str = Field(..., description="Item identifier to book")
    traveler_name: str = Field(..., description="Primary traveler's name")
    traveler_email: str = Field(..., description="Contact email")
    special_requests: Optional[str] = Field(default=None)
    
    class Config:
        json_schema_extra = {
            "example": {
                "booking_type": "hotel",
                "item_id": "HTL-12345",
                "traveler_name": "John Doe",
                "traveler_email": "john@example.com"
            }
        }


class BookingResponse(BaseModel):
    """Response containing booking confirmation."""
    booking_id: str
    confirmation_number: str
    booking_type: str
    status: str
    traveler: Dict[str, str]
    item_details: Optional[Dict[str, Any]]
    policies: Dict[str, str]
    created_at: datetime


class HealthResponse(BaseModel):
    """API health check response."""
    status: str
    version: str
    timestamp: datetime
    services: Dict[str, str]


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
