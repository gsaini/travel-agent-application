"""
Main entry point for the Travel Agent Application.
"""

import asyncio
from datetime import datetime

import uvicorn

from src.api.routes import app
from src.config import settings
from src.utils.logger import get_logger, setup_logging

logger = get_logger(__name__)


def run_api():
    """Run the FastAPI server."""
    logger.info("Starting Travel Agent API...")
    logger.info(f"API docs available at: http://{settings.api.host}:{settings.api.port}/docs")
    
    uvicorn.run(
        "src.api.routes:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=settings.api.reload,
        log_level=settings.log_level.lower(),
    )


def demo_chat():
    """Run a demonstration chat session."""
    from src.agents import TravelAgent
    
    logger.info("=" * 60)
    logger.info("Travel Agent Application - Demo Chat")
    logger.info("=" * 60)
    
    # Initialize agent
    agent = TravelAgent(user_id="demo_user")
    
    # Sample conversation
    messages = [
        "I want to plan a romantic trip to Paris for next month",
        "My budget is around $3000 for two people",
        "We prefer boutique hotels and love wine tasting",
    ]
    
    for message in messages:
        logger.info(f"\n👤 User: {message}")
        
        try:
            response = agent.chat(message)
            logger.info(f"\n🤖 Agent: {response.get('message', 'No response')}")
        except Exception as e:
            logger.error(f"Demo error: {e}")
    
    logger.info("=" * 60)


def interactive_chat():
    """Run an interactive chat session."""
    from src.agents import TravelAgent
    
    print("\n" + "=" * 60)
    print("✈️  Welcome to the Travel Agent!")
    print("=" * 60)
    print("\nI'm your AI travel assistant. Tell me about your dream trip!")
    print("Type 'quit' or 'exit' to end the conversation.\n")
    
    agent = TravelAgent(user_id="interactive_user")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit", "bye"]:
                print("\n✈️ Thank you for using Travel Agent! Have a great trip! ✨\n")
                break
            
            response = agent.chat(user_input)
            print(f"\n🤖 Travel Agent: {response.get('message', 'Let me help you with that...')}\n")
            
        except KeyboardInterrupt:
            print("\n\n✈️ Goodbye! Safe travels! ✨\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


def main():
    """Main entry point."""
    import sys
    
    setup_logging(
        log_level=settings.log_level,
        log_file=settings.log_file,
    )
    
    logger.info("=" * 60)
    logger.info("Travel Agent Application")
    logger.info(f"Version: 1.0.0")
    logger.info(f"Started at: {datetime.utcnow().isoformat()}")
    logger.info("=" * 60)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "api":
            run_api()
        elif command == "demo":
            demo_chat()
        elif command == "chat":
            interactive_chat()
        else:
            print(f"Unknown command: {command}")
            print("Available commands: api, demo, chat")
            sys.exit(1)
    else:
        # Default: run API
        run_api()


if __name__ == "__main__":
    main()
