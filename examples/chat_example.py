#!/usr/bin/env python3
"""
Example usage of PantryPal Agent
"""

import asyncio
import sys
import logging
from pathlib import Path
from typing import List

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.agent import PantryPalAgent

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main() -> None:
    """Example of using the PantryPal agent for meal planning conversations."""
    
    print("🍽️  PantryPal Agent Example")
    print("=" * 40)
    
    try:
        # Initialize the agent
        agent = PantryPalAgent()
        
        # Example conversation
        messages = [
            "Hi! I need help planning my meals for this week.",
            "I'm vegetarian and I like Indian food.",
            "Can you suggest some meals for Monday lunch?",
            "What ingredients do I need for that recipe?",
            "Can you add that to my meal plan?"
        ]
        
        session_id = "example_session"
        
        for i, message in enumerate(messages, 1):
            print(f"\n👤 User: {message}")
            print("🤖 Assistant: ", end="", flush=True)
            
            try:
                # Get streaming response
                async for chunk in agent.chat(message, session_id):
                    print(chunk, end="", flush=True)
            except Exception as e:
                logger.error(f"Error in chat iteration {i}: {str(e)}")
                print(f"Error: {str(e)}")
            
            print()  # New line after response
        
        # Show session state
        print("\n📊 Session State:")
        state = agent.get_session_state(session_id)
        if state:
            print(f"  Messages: {len(state.messages)}")
            print(f"  User Preferences: {state.user_preferences}")
            print(f"  Current Plan: {state.current_plan}")
            print(f"  Context: {state.context}")
        else:
            print("  No session state available")
        
        print("\n✅ Example completed!")
        
    except Exception as e:
        logger.error(f"Error in main example: {str(e)}")
        print(f"❌ Example failed: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main()) 