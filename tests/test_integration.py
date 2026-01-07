"""
Integration tests for the Travel Agent Application.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client."""
    from src.api.routes import app
    return TestClient(app)


class TestAPIRoot:
    """Test API root endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "services" in data


class TestFlightSearchAPI:
    """Test flight search API endpoints."""
    
    def test_search_flights_success(self, client):
        """Test successful flight search."""
        response = client.post(
            "/api/v1/search/flights",
            json={
                "origin": "JFK",
                "destination": "CDG",
                "departure_date": "2024-06-15",
                "passengers": 2
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "flights" in data
        assert data["origin"] == "JFK"
    
    def test_search_flights_with_return(self, client):
        """Test round trip flight search."""
        response = client.post(
            "/api/v1/search/flights",
            json={
                "origin": "LAX",
                "destination": "LHR",
                "departure_date": "2024-06-15",
                "return_date": "2024-06-22",
                "passengers": 1,
                "cabin_class": "economy"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["return_date"] == "2024-06-22"


class TestHotelSearchAPI:
    """Test hotel search API endpoints."""
    
    def test_search_hotels_success(self, client):
        """Test successful hotel search."""
        response = client.post(
            "/api/v1/search/hotels",
            json={
                "location": "Paris",
                "check_in": "2024-06-15",
                "check_out": "2024-06-22",
                "guests": 2
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "hotels" in data
        assert data["location"] == "Paris"


class TestActivitySearchAPI:
    """Test activity search API endpoints."""
    
    def test_search_activities_success(self, client):
        """Test successful activity search."""
        response = client.post(
            "/api/v1/search/activities",
            json={
                "location": "Tokyo",
                "category": "food"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "activities" in data


class TestTripPlanningAPI:
    """Test trip planning API endpoints."""
    
    def test_plan_trip_success(self, client):
        """Test successful trip planning."""
        response = client.post(
            "/api/v1/plan",
            json={
                "destination": "Paris",
                "departure_date": "2024-06-15",
                "return_date": "2024-06-22",
                "origin": "NYC",
                "travelers": 2,
                "budget": 5000,
                "trip_type": "romantic"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["destination"] == "Paris"
        assert "flights" in data
        assert "hotels" in data


class TestLocationAPI:
    """Test location and utility API endpoints."""
    
    def test_weather_endpoint(self, client):
        """Test weather forecast endpoint."""
        response = client.get("/api/v1/weather/Paris")
        assert response.status_code == 200
        data = response.json()
        assert "forecast" in data
    
    def test_location_info_endpoint(self, client):
        """Test location info endpoint."""
        response = client.get("/api/v1/location/Paris")
        assert response.status_code == 200
        data = response.json()
        assert "country" in data
    
    def test_distance_endpoint(self, client):
        """Test distance calculation endpoint."""
        response = client.get("/api/v1/distance?origin=New York&destination=Paris")
        assert response.status_code == 200
        data = response.json()
        assert "distance_km" in data


class TestRecommendationsAPI:
    """Test recommendations API."""
    
    def test_get_recommendations(self, client):
        """Test getting destination recommendations."""
        response = client.get("/api/v1/recommendations/romantic")
        assert response.status_code == 200
        data = response.json()
        assert "destinations" in data
        assert len(data["destinations"]) > 0
