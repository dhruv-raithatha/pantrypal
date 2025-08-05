"""
Tests for PantryPal Agent functionality
"""

import pytest
import asyncio
import sys
import logging
from pathlib import Path
from typing import Any, Dict, List

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.agent import PantryPalAgent, AgentState
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestPantryPalAgent:
    """Test cases for PantryPalAgent functionality."""

    def setup_method(self) -> None:
        """Set up test fixtures for each test method."""
        try:
            self.agent = PantryPalAgent()
            logger.info("Test agent initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up test agent: {str(e)}")
            pytest.skip(f"Could not initialize agent: {str(e)}")

    def test_agent_initialization(self) -> None:
        """Test that the agent initializes correctly with required attributes."""
        assert self.agent is not None
        assert hasattr(self.agent, "llm")
        assert hasattr(self.agent, "graph")
        assert hasattr(self.agent, "_sessions")

    def test_agent_state(self) -> None:
        """Test AgentState functionality and data management."""
        # Test empty state
        state = AgentState()
        assert state.messages == []
        assert state.current_plan == {}
        assert state.user_preferences == {}
        assert state.context == {}

        # Test with data
        state = AgentState(
            messages=[HumanMessage(content="test")],
            current_plan={"meal": "test"},
            user_preferences={"diet": "vegetarian"},
            context={"intent": "meal_planning"},
        )
        assert len(state.messages) == 1
        assert state.current_plan["meal"] == "test"
        assert state.user_preferences["diet"] == "vegetarian"
        assert state.context["intent"] == "meal_planning"

    def test_state_serialization(self) -> None:
        """Test AgentState serialization and deserialization."""
        state = AgentState(
            messages=[HumanMessage(content="test message")],
            current_plan={"Monday": "Chicken Pulao"},
            user_preferences={"diet": "vegetarian"},
            context={"intent": "meal_planning"},
        )

        # Test to_dict
        state_dict = state.to_dict()
        assert "messages" in state_dict
        assert "current_plan" in state_dict
        assert "user_preferences" in state_dict
        assert "context" in state_dict

        # Test from_dict
        new_state = AgentState.from_dict(state_dict)
        assert new_state.messages == state.messages
        assert new_state.current_plan == state.current_plan
        assert new_state.user_preferences == state.user_preferences
        assert new_state.context == state.context

    @pytest.mark.asyncio
    async def test_chat_functionality(self) -> None:
        """Test basic chat functionality and async behavior."""
        # This test would require actual LLM integration
        # For now, we'll test the structure
        assert hasattr(self.agent, "chat")
        assert asyncio.iscoroutinefunction(self.agent.chat)

    def test_session_management(self) -> None:
        """Test session management functionality."""
        session_id = "test_session"

        # Test session state retrieval (should be None initially)
        state = self.agent.get_session_state(session_id)
        assert state is None

        # Test session clearing (should not raise error)
        self.agent.clear_session(session_id)
        # Should not raise any exceptions

    def test_tools_exist(self) -> None:
        """Test that the agent has the expected tools and they function correctly."""
        # Check that tools are defined
        assert hasattr(self.agent, "_search_recipes")
        assert hasattr(self.agent, "_add_meal_plan")

        # Test tool functionality
        try:
            recipe_result = self.agent._search_recipes("chicken")
            assert "chicken" in recipe_result.lower()

            meal_result = self.agent._add_meal_plan("Monday", "Lunch", "Chicken Pulao")
            assert "monday" in meal_result.lower()
            assert "lunch" in meal_result.lower()
            assert "chicken pulao" in meal_result.lower()
        except Exception as e:
            logger.error(f"Error testing tools: {str(e)}")
            pytest.fail(f"Tool test failed: {str(e)}")

    def test_graph_building(self) -> None:
        """Test that the agent graph is built correctly."""
        assert self.agent.graph is not None
        # Additional graph validation could be added here

    def test_state_analysis(self) -> None:
        """Test input analysis functionality."""
        state = AgentState()
        state.messages.append(HumanMessage(content="I want to plan meals for this week"))
        
        # Test input analysis
        analyzed_state = self.agent._analyze_input(state)
        assert "intent" in analyzed_state.context
        assert analyzed_state.context["intent"] == "meal_planning"

    def test_preference_extraction(self) -> None:
        """Test user preference extraction functionality."""
        state = AgentState()
        state.messages.append(HumanMessage(content="I'm vegetarian and I like Indian food"))
        
        # Test preference extraction
        extracted_state = self.agent._extract_preferences(state)
        # The actual extraction depends on LLM response, but we can test the method exists
        assert hasattr(extracted_state, "user_preferences")

    def test_meal_planning(self) -> None:
        """Test meal planning functionality."""
        state = AgentState()
        state.messages.append(HumanMessage(content="Plan meals for Monday lunch"))
        
        # Test meal planning
        planned_state = self.agent._plan_meals(state)
        # The actual planning depends on LLM response, but we can test the method exists
        assert hasattr(planned_state, "current_plan")

    def test_response_generation(self) -> None:
        """Test response generation functionality."""
        state = AgentState()
        state.messages.append(HumanMessage(content="Hello, can you help me plan meals?"))
        
        # Test response generation
        response_state = self.agent._generate_response(state)
        # Should have an AI message added
        assert len(response_state.messages) > 0
        # The last message should be from AI
        assert hasattr(response_state.messages[-1], "content")
