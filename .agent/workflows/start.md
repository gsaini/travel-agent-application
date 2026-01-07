---
description: Quick start the Travel Agent Application project
---

# Quick Start Workflow

## Prerequisites Check

1. Ensure Python 3.11+ is installed
2. Ensure you have an OpenAI API key

## Setup Steps

// turbo

1. Create and activate virtual environment:

```bash
cd /Users/gopalsaini/Documents/Source/ai-agents-playgrounds/travel-agent-application
python -m venv venv
source venv/bin/activate
```

// turbo 2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set up environment variables:

```bash
cp .env.example .env
```

Then edit `.env` and add your `OPENAI_API_KEY`.

// turbo 4. Run the API server:

```bash
python -m src.main api
```

The API will be available at http://localhost:8000
API docs at http://localhost:8000/docs

## Alternative Run Modes

// turbo

- **Interactive chat mode:**

```bash
python -m src.main chat
```

// turbo

- **Demo conversation:**

```bash
python -m src.main demo
```

## Docker Setup (Alternative)

// turbo

1. Start all services with Docker:

```bash
docker-compose up --build
```

This starts: API server, PostgreSQL, Redis, ChromaDB

## Running Tests

// turbo

```bash
pytest
```

// turbo
With coverage:

```bash
pytest --cov=src --cov-report=html
```

## Project Context

For full project context and architecture details, see:
`.agent/project-context.md`
