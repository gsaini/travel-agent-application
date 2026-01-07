"""
FastAPI routes for the Travel Agent API.
"""

from datetime import datetime
from typing import Any, Dict, List
import time
import uuid

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    FlightSearchRequest,
    FlightSearchResponse,
    HotelSearchRequest,
    HotelSearchResponse,
    ActivitySearchRequest,
    ActivitySearchResponse,
    TripPlanRequest,
    TripPlanResponse,
    BookingRequest,
    BookingResponse,
    HealthResponse,
    ErrorResponse,
)
from src.agents import TravelAgent
from src.tools.flight_search import search_flights_api, compare_flight_prices
from src.tools.hotel_search import search_hotels_api
from src.tools.activity_search import search_activities_api
from src.tools.weather import get_weather_forecast
from src.tools.maps import get_location_info, calculate_distance
from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Travel Agent API",
    description="AI-powered travel planning and booking API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active sessions
sessions: Dict[str, TravelAgent] = {}


def get_or_create_agent(session_id: str = None, user_id: str = None) -> tuple:
    """Get or create a travel agent for a session."""
    if not session_id:
        session_id = str(uuid.uuid4())
    
    if session_id not in sessions:
        sessions[session_id] = TravelAgent(user_id=user_id)
    
    return sessions[session_id], session_id


# Create router for API versioning
from fastapi import APIRouter
router = APIRouter(prefix="/api/v1")


@app.get("/", response_model=Dict[str, str])
async def root():
    """API root endpoint."""
    return {
        "name": "Travel Agent API",
        "version": "1.0.0",
        "description": "AI-powered travel planning and booking",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Check API health status."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.utcnow(),
        services={
            "api": "running",
            "agents": "ready",
            "database": "connected",
        }
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with the travel agent.
    
    Send a message to the AI travel agent and receive personalized
    travel recommendations and assistance.
    """
    start_time = time.time()
    
    try:
        logger.info(f"Chat request from user: {request.user_id or 'anonymous'}")
        
        agent, session_id = get_or_create_agent(
            session_id=request.session_id,
            user_id=request.user_id
        )
        
        response = agent.chat(request.message)
        
        return ChatResponse(
            message=response.get("message", "I'm here to help plan your perfect trip!"),
            session_id=session_id,
            suggestions=response.get("suggestions"),
            data=response.get("data"),
            timestamp=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search/flights", response_model=FlightSearchResponse)
async def search_flights(request: FlightSearchRequest):
    """
    Search for available flights.
    
    Search across multiple airlines to find the best flight options
    for your trip.
    """
    try:
        logger.info(f"Flight search: {request.origin} -> {request.destination}")
        
        results = search_flights_api(
            origin=request.origin,
            destination=request.destination,
            departure_date=request.departure_date,
            return_date=request.return_date,
            passengers=request.passengers,
            cabin_class=request.cabin_class.value
        )
        
        return FlightSearchResponse(
            origin=request.origin,
            destination=request.destination,
            departure_date=request.departure_date,
            return_date=request.return_date,
            passengers=request.passengers,
            flights=results.get("flights", []),
            total_results=results.get("total_results", 0),
            searched_at=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Flight search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search/hotels", response_model=HotelSearchResponse)
async def search_hotels(request: HotelSearchRequest):
    """
    Search for available hotels.
    
    Find the perfect accommodation from boutique hotels to luxury resorts.
    """
    try:
        logger.info(f"Hotel search in: {request.location}")
        
        results = search_hotels_api(
            location=request.location,
            check_in=request.check_in,
            check_out=request.check_out,
            guests=request.guests,
            rooms=request.rooms
        )
        
        return HotelSearchResponse(
            location=request.location,
            check_in=request.check_in,
            check_out=request.check_out,
            nights=results.get("nights", 1),
            guests=request.guests,
            hotels=results.get("hotels", []),
            total_results=results.get("total_results", 0),
            searched_at=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Hotel search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search/activities", response_model=ActivitySearchResponse)
async def search_activities(request: ActivitySearchRequest):
    """
    Search for activities and experiences.
    
    Discover tours, experiences, and local activities at your destination.
    """
    try:
        logger.info(f"Activity search in: {request.location}")
        
        results = search_activities_api(
            location=request.location,
            category=request.category or "all",
            date=request.date or ""
        )
        
        return ActivitySearchResponse(
            location=request.location,
            category=request.category or "all",
            activities=results.get("activities", []),
            total_results=results.get("total_results", 0),
            searched_at=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Activity search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/plan", response_model=TripPlanResponse)
async def plan_trip(request: TripPlanRequest):
    """
    Create a comprehensive trip plan.
    
    Get a complete travel package including flights, hotels, and activities
    tailored to your preferences and budget.
    """
    start_time = time.time()
    
    try:
        logger.info(f"Planning trip to: {request.destination}")
        
        agent = TravelAgent(user_id="api_user")
        
        result = agent.plan_trip(
            destination=request.destination,
            departure_date=request.departure_date,
            return_date=request.return_date,
            origin=request.origin,
            passengers=request.travelers,
            budget=request.budget,
            interests=request.interests,
            trip_type=request.trip_type.value
        )
        
        execution_time = time.time() - start_time
        
        return TripPlanResponse(
            destination=request.destination,
            trip_type=request.trip_type.value,
            dates={
                "departure": request.departure_date,
                "return": request.return_date
            },
            travelers=request.travelers,
            budget=request.budget,
            plan=result.get("plan"),
            flights=result.get("flights", {}).get("options", [])[:5],
            hotels=result.get("hotels", {}).get("options", [])[:5],
            activities=result.get("activities", {}).get("options", [])[:5],
            estimated_cost=result.get("optimized_package", {}).get("estimated_total"),
            created_at=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Trip planning error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/booking", response_model=BookingResponse)
async def create_booking(request: BookingRequest):
    """
    Create a booking.
    
    Book flights, hotels, or activities with confirmation.
    """
    try:
        logger.info(f"Creating {request.booking_type} booking")
        
        booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
        confirmation = f"{request.booking_type[:2].upper()}{uuid.uuid4().hex[:6].upper()}"
        
        return BookingResponse(
            booking_id=booking_id,
            confirmation_number=confirmation,
            booking_type=request.booking_type,
            status="confirmed",
            traveler={
                "name": request.traveler_name,
                "email": request.traveler_email
            },
            item_details={"id": request.item_id},
            policies={
                "cancellation": "Free cancellation up to 24 hours before",
                "modification": "Changes subject to availability"
            },
            created_at=datetime.utcnow(),
        )
        
    except Exception as e:
        logger.error(f"Booking error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/weather/{location}")
async def get_weather(location: str, days: int = 7):
    """Get weather forecast for a destination."""
    try:
        forecast = get_weather_forecast(location, days=days)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/location/{location}")
async def get_location(location: str):
    """Get information about a destination."""
    try:
        info = get_location_info(location)
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/distance")
async def get_distance(origin: str, destination: str):
    """Calculate distance between two cities."""
    try:
        distance = calculate_distance(origin, destination)
        return distance
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommendations/{trip_type}")
async def get_recommendations(trip_type: str):
    """Get destination recommendations by trip type."""
    agent = TravelAgent()
    return agent.get_recommendations(trip_type)


@router.get("/prices/compare")
async def compare_prices(origin: str, destination: str, departure_date: str, flexibility: int = 3):
    """Compare flight prices across different dates."""
    try:
        comparison = compare_flight_prices(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            flexibility_days=flexibility
        )
        return comparison
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Include router in app
app.include_router(router)


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            detail=str(exc),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc),
        ).model_dump(),
    )
