# Travel Agent Application - Project Context

> **Last Updated:** 2026-01-06
> **Author:** Gopal Saini

## Overview

The Travel Agent Application is an **Agentic AI system** that integrates tools and manages contexts to create personalized travel packages. It follows the same architecture pattern as the Financial Research Analyst Agent.

## Technology Stack

| Category        | Technology                  |
| --------------- | --------------------------- |
| Language        | Python 3.11+                |
| Agent Framework | LangGraph, LangChain        |
| LLM Provider    | OpenAI GPT-4 / Claude       |
| API Framework   | FastAPI                     |
| Context Storage | Redis                       |
| Database        | PostgreSQL (SQLite for dev) |
| Vector Store    | ChromaDB                    |

## Project Structure

```
travel-agent-application/
├── src/
│   ├── __init__.py              # Package init, version info
│   ├── main.py                  # Entry point (api, demo, chat modes)
│   ├── config.py                # Pydantic settings management
│   │
│   ├── agents/                  # 🤖 AI Agents (6 specialized + orchestrator)
│   │   ├── __init__.py          # Exports all agents
│   │   ├── base.py              # BaseAgent abstract class with LLM integration
│   │   ├── orchestrator.py      # SupervisorAgent + TravelAgent (main interface)
│   │   ├── planner.py           # PlannerAgent - trip planning & itineraries
│   │   ├── flight.py            # FlightAgent - flight search & comparison
│   │   ├── hotel.py             # HotelAgent - accommodation search
│   │   ├── activity.py          # ActivityAgent - tours & experiences
│   │   ├── budget.py            # BudgetAgent - cost optimization
│   │   └── booking.py           # BookingAgent - reservations
│   │
│   ├── api/                     # 🌐 FastAPI REST API
│   │   ├── __init__.py
│   │   ├── routes.py            # All API endpoints (/api/v1/*)
│   │   └── schemas.py           # Pydantic request/response models
│   │
│   ├── tools/                   # 🔧 Travel API Integration Tools
│   │   ├── __init__.py
│   │   ├── flight_search.py     # search_flights_api(), get_flight_details()
│   │   ├── hotel_search.py      # search_hotels_api(), get_hotel_details()
│   │   ├── activity_search.py   # search_activities_api(), get_activity_details()
│   │   ├── weather.py           # get_weather_forecast(), get_best_time_to_visit()
│   │   └── maps.py              # calculate_distance(), get_location_info()
│   │
│   ├── context/                 # 📝 Context & Session Management
│   │   ├── __init__.py
│   │   ├── context_manager.py   # ContextManager - conversation history, entities
│   │   ├── user_profile.py      # UserProfile - preferences, travel history
│   │   └── trip_context.py      # TripContext - current trip state, selections
│   │
│   └── utils/                   # 🛠️ Utilities
│       ├── __init__.py
│       ├── logger.py            # Loguru logging setup
│       ├── formatters.py        # Price, date, duration formatters
│       └── validators.py        # Input validation utilities
│
├── tests/
│   ├── __init__.py
│   ├── test_unit.py             # Unit tests for tools, formatters, context
│   └── test_integration.py      # API endpoint integration tests
│
├── config/
│   └── agents.yaml              # Agent configuration and behaviors
│
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── Dockerfile                   # Multi-stage Docker build
├── docker-compose.yml           # API + PostgreSQL + Redis + ChromaDB
├── pytest.ini                   # Pytest configuration
├── LICENSE                      # MIT License
├── CONTRIBUTING.md              # Contribution guidelines
└── README.md                    # Full project documentation
```

## Key Components

### 1. Agents (`src/agents/`)

All agents inherit from `BaseAgent` which provides:

- LLM initialization with OpenAI
- Tool management with LangChain
- Async execution via `execute()` and `execute_sync()`
- State management with `AgentState`

**Agent Hierarchy:**

```
TravelAgent (High-level interface)
    └── SupervisorAgent (Orchestrator)
            ├── PlannerAgent
            ├── FlightAgent
            ├── HotelAgent
            ├── ActivityAgent
            ├── BudgetAgent
            └── BookingAgent
```

### 2. API Endpoints (`src/api/routes.py`)

| Endpoint                              | Method | Description                 |
| ------------------------------------- | ------ | --------------------------- |
| `/`                                   | GET    | API info                    |
| `/health`                             | GET    | Health check                |
| `/api/v1/chat`                        | POST   | Chat with agent             |
| `/api/v1/search/flights`              | POST   | Search flights              |
| `/api/v1/search/hotels`               | POST   | Search hotels               |
| `/api/v1/search/activities`           | POST   | Search activities           |
| `/api/v1/plan`                        | POST   | Create trip plan            |
| `/api/v1/booking`                     | POST   | Make booking                |
| `/api/v1/weather/{location}`          | GET    | Weather forecast            |
| `/api/v1/location/{location}`         | GET    | Location info               |
| `/api/v1/distance`                    | GET    | Distance between cities     |
| `/api/v1/recommendations/{trip_type}` | GET    | Destination recommendations |
| `/api/v1/prices/compare`              | GET    | Flight price comparison     |

### 3. Tools (`src/tools/`)

All tools return mock data for demonstration. In production, integrate with:

- **Flights**: Amadeus, Skyscanner, Google Flights API
- **Hotels**: Booking.com, Hotels.com, Expedia API
- **Activities**: Viator, GetYourGuide API
- **Weather**: OpenWeatherMap API
- **Maps**: Google Maps, Mapbox API

### 4. Context Management (`src/context/`)

- **ContextManager**: Session-based conversation history, extracted entities
- **UserProfile**: Travel preferences, loyalty programs, trip history
- **TripContext**: Current trip state, selected options, budget tracking

### 5. Configuration (`src/config.py`)

Uses `pydantic-settings` for environment-based configuration:

- `LLMSettings`: OpenAI/Anthropic API keys, model settings
- `TravelAPISettings`: Amadeus, Booking, Viator API keys
- `DatabaseSettings`: PostgreSQL/SQLite, Redis URLs
- `AgentSettings`: Max iterations, timeouts
- `APISettings`: Host, port, CORS origins

## Running the Application

```bash
# API Server
python -m src.main api

# Demo conversation
python -m src.main demo

# Interactive chat
python -m src.main chat

# With Docker
docker-compose up --build
```

## Environment Variables

Key variables in `.env`:

- `OPENAI_API_KEY` - Required for LLM
- `AMADEUS_API_KEY` / `AMADEUS_API_SECRET` - Flight search
- `BOOKING_API_KEY` - Hotel search
- `VIATOR_API_KEY` - Activity search
- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Session/cache storage

## Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src --cov-report=html
```

## Related Projects

This project follows the same architecture as:

- `/Users/gopalsaini/Documents/Source/ai-agents-playgrounds/financial-research-analyst-agent`

Both use the same patterns:

- BaseAgent with abstract methods `_get_default_tools()` and `_get_system_prompt()`
- LangChain `@tool` decorator for tool creation
- FastAPI for REST API
- Pydantic for schemas and settings
- Loguru for logging
