"""
Unit tests for the Travel Agent Application.
"""

import pytest
from datetime import datetime, timedelta


class TestFlightSearch:
    """Tests for flight search functionality."""
    
    def test_search_flights_returns_results(self):
        """Test that flight search returns results."""
        from src.tools.flight_search import search_flights_api
        
        result = search_flights_api(
            origin="JFK",
            destination="CDG",
            departure_date="2024-06-15",
            passengers=2
        )
        
        assert "flights" in result
        assert len(result["flights"]) > 0
        assert result["origin"] == "JFK"
        assert result["destination"] == "CDG"
    
    def test_round_trip_flight_search(self):
        """Test round trip flight search."""
        from src.tools.flight_search import search_flights_api
        
        result = search_flights_api(
            origin="LAX",
            destination="LHR",
            departure_date="2024-06-15",
            return_date="2024-06-22",
            passengers=1
        )
        
        assert result["return_date"] == "2024-06-22"
        # Round trip should be more expensive
        for flight in result["flights"]:
            assert flight.get("return_date") == "2024-06-22"
    
    def test_compare_flight_prices(self):
        """Test flight price comparison."""
        from src.tools.flight_search import compare_flight_prices
        
        result = compare_flight_prices(
            origin="JFK",
            destination="CDG",
            departure_date="2024-06-15",
            flexibility_days=3
        )
        
        assert "prices" in result
        assert len(result["prices"]) == 7  # 3 days before + target + 3 days after
        assert "cheapest_date" in result


class TestHotelSearch:
    """Tests for hotel search functionality."""
    
    def test_search_hotels_returns_results(self):
        """Test that hotel search returns results."""
        from src.tools.hotel_search import search_hotels_api
        
        result = search_hotels_api(
            location="Paris",
            check_in="2024-06-15",
            check_out="2024-06-22",
            guests=2
        )
        
        assert "hotels" in result
        assert len(result["hotels"]) > 0
        assert result["location"] == "Paris"
    
    def test_hotel_nights_calculation(self):
        """Test nights calculation is correct."""
        from src.tools.hotel_search import search_hotels_api
        
        result = search_hotels_api(
            location="Tokyo",
            check_in="2024-06-15",
            check_out="2024-06-20",
            guests=2
        )
        
        assert result["nights"] == 5


class TestActivitySearch:
    """Tests for activity search functionality."""
    
    def test_search_activities_returns_results(self):
        """Test that activity search returns results."""
        from src.tools.activity_search import search_activities_api
        
        result = search_activities_api(
            location="Paris",
            category="food"
        )
        
        assert "activities" in result
        assert len(result["activities"]) > 0
    
    def test_search_all_categories(self):
        """Test searching all activity categories."""
        from src.tools.activity_search import search_activities_api
        
        result = search_activities_api(
            location="Tokyo",
            category="all"
        )
        
        assert len(result["activities"]) > 0


class TestWeather:
    """Tests for weather functionality."""
    
    def test_get_weather_forecast(self):
        """Test weather forecast retrieval."""
        from src.tools.weather import get_weather_forecast
        
        result = get_weather_forecast("Paris", days=5)
        
        assert "forecast" in result
        assert len(result["forecast"]) == 5
        assert "packing_tips" in result
    
    def test_weather_summary(self):
        """Test weather summary is included."""
        from src.tools.weather import get_weather_forecast
        
        result = get_weather_forecast("Tokyo")
        
        assert "summary" in result
        assert "average_high_c" in result["summary"]


class TestMaps:
    """Tests for maps functionality."""
    
    def test_calculate_distance(self):
        """Test distance calculation between cities."""
        from src.tools.maps import calculate_distance
        
        result = calculate_distance("New York", "Paris")
        
        assert "distance_km" in result
        assert result["distance_km"] > 5000  # NY to Paris is ~5800km
    
    def test_get_location_info(self):
        """Test location information retrieval."""
        from src.tools.maps import get_location_info
        
        result = get_location_info("Paris")
        
        assert result["country"] == "France"
        assert "currency" in result
        assert "public_transport" in result


class TestFormatters:
    """Tests for formatting utilities."""
    
    def test_format_price(self):
        """Test price formatting."""
        from src.utils.formatters import format_price
        
        assert format_price(1234.56, "USD") == "$1,234.56"
        assert format_price(1234.56, "EUR") == "€1,234.56"
        assert format_price(1000, "JPY") == "¥1,000"
    
    def test_format_duration(self):
        """Test duration formatting."""
        from src.utils.formatters import format_duration
        
        assert format_duration(30) == "30m"
        assert format_duration(90) == "1h 30m"
        assert format_duration(120) == "2h"
    
    def test_format_flight_route(self):
        """Test flight route formatting."""
        from src.utils.formatters import format_flight_route
        
        assert format_flight_route("JFK", "CDG", 0) == "JFK → CDG (Direct)"
        assert format_flight_route("JFK", "CDG", 1) == "JFK → CDG (1 stop)"
        assert format_flight_route("JFK", "CDG", 2) == "JFK → CDG (2 stops)"


class TestValidators:
    """Tests for validation utilities."""
    
    def test_validate_airport_code(self):
        """Test airport code validation."""
        from src.utils.validators import validate_airport_code
        
        valid, error = validate_airport_code("JFK")
        assert valid is True
        
        valid, error = validate_airport_code("XX")
        assert valid is False
    
    def test_validate_date_range(self):
        """Test date range validation."""
        from src.utils.validators import validate_date_range
        from datetime import date, timedelta
        
        # Valid range
        start = date.today() + timedelta(days=10)
        end = start + timedelta(days=7)
        valid, error = validate_date_range(start, end)
        assert valid is True
        
        # End before start
        valid, error = validate_date_range(end, start)
        assert valid is False
    
    def test_validate_passenger_count(self):
        """Test passenger count validation."""
        from src.utils.validators import validate_passenger_count
        
        valid, error = validate_passenger_count(2, 1, 0)
        assert valid is True
        
        # Too many infants
        valid, error = validate_passenger_count(1, 0, 2)
        assert valid is False
        assert "infants" in error.lower()


class TestContextManager:
    """Tests for context management."""
    
    def test_add_message(self):
        """Test adding messages to context."""
        from src.context.context_manager import ContextManager
        
        ctx = ContextManager()
        ctx.add_message("user", "Hello")
        ctx.add_message("assistant", "Hi there!")
        
        messages = ctx.get_recent_messages(10)
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
    
    def test_set_current_trip(self):
        """Test setting current trip."""
        from src.context.context_manager import ContextManager
        
        ctx = ContextManager()
        ctx.set_current_trip({
            "destination": "Paris",
            "departure_date": "2024-06-15"
        })
        
        trip = ctx.get_current_trip()
        assert trip["destination"] == "Paris"
    
    def test_preferences(self):
        """Test preference management."""
        from src.context.context_manager import ContextManager
        
        ctx = ContextManager()
        ctx.set_preference("hotel_style", "boutique")
        
        assert ctx.get_preference("hotel_style") == "boutique"
        assert ctx.get_preference("nonexistent", "default") == "default"


class TestTripContext:
    """Tests for trip context."""
    
    def test_budget_tracking(self):
        """Test budget tracking."""
        from src.context.trip_context import TripContext
        
        trip = TripContext()
        trip.set_budget(5000)
        
        trip.select_flight({"price": 800})
        trip.select_hotel({"total_price": 1500})
        
        assert trip.get_estimated_total() == 2300
        assert trip.remaining_budget == 2700
        assert trip.is_within_budget()
    
    def test_duration_calculation(self):
        """Test trip duration calculation."""
        from src.context.trip_context import TripContext
        
        trip = TripContext()
        trip.set_dates("2024-06-15", "2024-06-22")
        
        assert trip.get_duration_nights() == 7
