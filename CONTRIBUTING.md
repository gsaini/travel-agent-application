# Contributing to Travel Agent Application

Thank you for your interest in contributing to the Travel Agent Application! This document provides guidelines and information for contributors.

## Getting Started

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (optional)
- API keys for travel services (Amadeus, etc.)

### Development Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-org/travel-agent-app.git
   cd travel-agent-app
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**

   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Run the application**
   ```bash
   python -m src.main api
   ```

## Code Style

We follow these conventions:

- **Python**: PEP 8 style guide
- **Formatting**: Black with default settings
- **Import sorting**: isort
- **Type hints**: Required for public functions
- **Docstrings**: Google style

### Running Linters

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Check types
mypy src/

# Lint code
flake8 src/ tests/
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_unit.py

# Run specific test
pytest tests/test_unit.py::TestFlightSearch::test_search_flights_returns_results
```

### Writing Tests

- Place unit tests in `tests/test_unit.py`
- Place integration tests in `tests/test_integration.py`
- Use descriptive test names that explain what's being tested
- Mock external API calls in unit tests

## Project Structure

```
travel-agent-application/
├── src/
│   ├── agents/         # AI agents
│   ├── api/            # FastAPI routes and schemas
│   ├── context/        # Context management
│   ├── tools/          # API integration tools
│   └── utils/          # Utility functions
├── tests/              # Test files
├── config/             # Configuration files
└── docs/               # Documentation
```

## Pull Request Process

1. **Create a branch**

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**

   - Follow the code style guidelines
   - Add tests for new functionality
   - Update documentation as needed

3. **Run tests and linters**

   ```bash
   pytest
   black src/ tests/
   flake8 src/ tests/
   ```

4. **Commit your changes**

   - Use clear, descriptive commit messages
   - Reference any related issues

5. **Push and create a PR**
   - Provide a clear description of changes
   - Link any related issues
   - Request review from maintainers

## Agent Development

When creating or modifying agents:

1. **Inherit from BaseAgent**

   - Implement `_get_default_tools()`
   - Implement `_get_system_prompt()`

2. **Create tools**

   - Use the `@tool` decorator from LangChain
   - Include clear docstrings
   - Handle errors gracefully

3. **Test the agent**
   - Test tool functionality
   - Test agent responses
   - Test error handling

## API Development

When adding API endpoints:

1. **Define schemas in `schemas.py`**
2. **Add routes in `routes.py`**
3. **Include proper error handling**
4. **Add integration tests**
5. **Update API documentation**

## Questions?

If you have questions, please:

- Open an issue for bugs or feature requests
- Start a discussion for general questions
- Reach out to maintainers

Thank you for contributing! ✈️
