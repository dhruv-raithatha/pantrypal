"""
PantryPal LangGraph Agent
Central communication point for meal planning conversations
"""

from typing import Dict, List, Any, Optional, AsyncGenerator, Union
import json
import logging
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Define the state schema for our agent
class AgentState:
    """State for the PantryPal agent conversation management."""

    def __init__(
        self,
        messages: Optional[List[Union[HumanMessage, AIMessage, SystemMessage]]] = None,
        current_plan: Optional[Dict[str, Any]] = None,
        user_preferences: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Initialize agent state with conversation data."""
        self.messages = messages or []
        self.current_plan = current_plan or {}
        self.user_preferences = user_preferences or {}
        self.context = context or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for serialization."""
        return {
            "messages": self.messages,
            "current_plan": self.current_plan,
            "user_preferences": self.user_preferences,
            "context": self.context,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentState":
        """Create state from dictionary for deserialization."""
        return cls(
            messages=data.get("messages", []),
            current_plan=data.get("current_plan", {}),
            user_preferences=data.get("user_preferences", {}),
            context=data.get("context", {}),
        )


class PantryPalAgent:
    """LangGraph agent for meal planning conversations with streaming responses."""

    def __init__(self) -> None:
        """Initialize the PantryPal agent with LLM and graph."""
        try:
            self.llm = ChatOpenAI(model="gpt-4", temperature=0.7, streaming=True)
            self.graph = self._build_graph()
            self._sessions: Dict[str, AgentState] = {}
            logger.info("PantryPal agent initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing PantryPal agent: {str(e)}")
            raise

    def _build_graph(self) -> Any:
        """Build the LangGraph workflow for conversation processing."""
        try:
            # Create the state graph
            workflow = StateGraph(AgentState)

            # Add nodes
            workflow.add_node("analyze_input", self._analyze_input)
            workflow.add_node("extract_preferences", self._extract_preferences)
            workflow.add_node("plan_meals", self._plan_meals)
            workflow.add_node("generate_response", self._generate_response)
            workflow.add_node(
                "tools", ToolNode([self._search_recipes, self._add_meal_plan])
            )

            # Define the edges
            workflow.set_entry_point("analyze_input")

            # Add conditional edges
            workflow.add_conditional_edges(
                "analyze_input",
                self._should_extract_preferences,
                {
                    "extract_preferences": "extract_preferences",
                    "plan_meals": "plan_meals",
                    "generate_response": "generate_response",
                },
            )

            workflow.add_conditional_edges(
                "extract_preferences",
                self._should_plan_meals,
                {"plan_meals": "plan_meals", "generate_response": "generate_response"},
            )

            workflow.add_conditional_edges(
                "plan_meals",
                self._should_use_tools,
                {"tools": "tools", "generate_response": "generate_response"},
            )

            workflow.add_edge("tools", "generate_response")
            workflow.add_edge("generate_response", END)

            return workflow.compile()
        except Exception as e:
            logger.error(f"Error building agent graph: {str(e)}")
            raise

    def _analyze_input(self, state: AgentState) -> AgentState:
        """Analyze user input to determine conversation intent."""
        if not state.messages:
            return state

        try:
            last_message = state.messages[-1]
            if isinstance(last_message, HumanMessage):
                content = last_message.content.lower()

                # Analyze intent
                if any(word in content for word in ["plan", "schedule", "add", "meal"]):
                    state.context["intent"] = "meal_planning"
                elif any(
                    word in content for word in ["preference", "like", "dislike", "diet"]
                ):
                    state.context["intent"] = "preference_update"
                elif any(word in content for word in ["recipe", "cook", "make"]):
                    state.context["intent"] = "recipe_search"
                else:
                    state.context["intent"] = "general_chat"

        except Exception as e:
            logger.error(f"Error analyzing input: {str(e)}")
            state.context["intent"] = "general_chat"

        return state

    def _should_extract_preferences(self, state: AgentState) -> str:
        """Determine if we should extract user preferences from the conversation."""
        intent = state.context.get("intent", "")
        return "extract_preferences" if intent == "preference_update" else "plan_meals"

    def _should_plan_meals(self, state: AgentState) -> str:
        """Determine if we should plan meals based on conversation context."""
        intent = state.context.get("intent", "")
        return "plan_meals" if intent == "meal_planning" else "generate_response"

    def _should_use_tools(self, state: AgentState) -> str:
        """Determine if we should use tools for recipe search or meal planning."""
        if state.context.get("needs_recipe_search", False):
            return "tools"
        return "generate_response"

    def _extract_preferences(self, state: AgentState) -> AgentState:
        """Extract user preferences from conversation using LLM."""
        if not state.messages:
            return state

        try:
            # Use LLM to extract preferences
            messages = [
                SystemMessage(
                    content="""You are a helpful assistant that extracts user food preferences.
                Extract dietary preferences, likes, dislikes, allergies, and cooking skill level.
                Return a JSON object with the following structure:
                {
                    "dietary_restrictions": [],
                    "likes": [],
                    "dislikes": [],
                    "allergies": [],
                    "cooking_skill": "beginner/intermediate/advanced",
                    "cuisine_preferences": []
                }"""
                ),
                *state.messages,
            ]

            response = self.llm.invoke(messages)

            # Try to parse JSON from response
            import re

            json_match = re.search(r"\{.*\}", response.content, re.DOTALL)
            if json_match:
                preferences = json.loads(json_match.group())
                state.user_preferences.update(preferences)
                logger.info("Successfully extracted user preferences")
            else:
                logger.warning("Could not parse preferences from LLM response")

        except Exception as e:
            logger.error(f"Error extracting preferences: {str(e)}")
            state.context["preference_analysis"] = response.content if 'response' in locals() else ""

        return state

    def _plan_meals(self, state: AgentState) -> AgentState:
        """Plan meals based on user input and preferences using LLM."""
        if not state.messages:
            return state

        try:
            # Use LLM to plan meals
            messages = [
                SystemMessage(
                    content="""You are a meal planning assistant. Based on the user's input and preferences,
                suggest meals for specific days and times. Consider:
                - User's dietary preferences and restrictions
                - Cooking skill level
                - Time constraints
                - Variety and nutrition
                
                Return a JSON object with meal suggestions:
                {
                    "suggestions": [
                        {
                            "day": "Monday",
                            "meal_time": "Lunch",
                            "recipe_name": "Chicken Pulao",
                            "reasoning": "Quick to make, uses available ingredients"
                        }
                    ]
                }"""
                ),
                *state.messages,
            ]

            response = self.llm.invoke(messages)

            # Try to parse JSON from response
            import re

            json_match = re.search(r"\{.*\}", response.content, re.DOTALL)
            if json_match:
                meal_plan = json.loads(json_match.group())
                state.current_plan.update(meal_plan)
                state.context["needs_recipe_search"] = True
                logger.info("Successfully planned meals")
            else:
                logger.warning("Could not parse meal plan from LLM response")

        except Exception as e:
            logger.error(f"Error planning meals: {str(e)}")
            state.context["meal_planning"] = response.content if 'response' in locals() else ""

        return state

    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate a natural language response based on conversation context."""
        if not state.messages:
            return state

        try:
            # Create context-aware system message
            system_content = """You are PantryPal, an AI-powered meal planning assistant. 
            Help users plan their meals, manage their grocery lists, and discover new recipes.
            Be friendly, helpful, and specific in your recommendations."""

            if state.user_preferences:
                system_content += (
                    f"\nUser preferences: {json.dumps(state.user_preferences, indent=2)}"
                )

            if state.current_plan:
                system_content += (
                    f"\nCurrent meal plan: {json.dumps(state.current_plan, indent=2)}"
                )

            messages = [SystemMessage(content=system_content), *state.messages]

            response = self.llm.invoke(messages)

            # Add AI response to messages
            state.messages.append(AIMessage(content=response.content))

        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            # Add fallback response
            state.messages.append(
                AIMessage(content="I'm sorry, I encountered an error. Please try again.")
            )

        return state

    @tool
    def _search_recipes(self, query: str) -> str:
        """Search for recipes based on user preferences and requirements."""
        try:
            # This would integrate with your recipe database
            # For now, return a placeholder
            logger.info(f"Recipe search requested for: {query}")
            return f"Found recipes matching '{query}': Chicken Pulao, Vegetable Curry, etc."
        except Exception as e:
            logger.error(f"Error searching recipes: {str(e)}")
            return f"Error searching recipes: {str(e)}"

    @tool
    def _add_meal_plan(self, day: str, meal_time: str, recipe_name: str) -> str:
        """Add a meal to the user's plan."""
        try:
            # This would integrate with your meal planning database
            logger.info(f"Adding meal plan: {recipe_name} for {day} {meal_time}")
            return f"Added {recipe_name} for {day} {meal_time}"
        except Exception as e:
            logger.error(f"Error adding meal plan: {str(e)}")
            return f"Error adding meal plan: {str(e)}"

    async def chat(
        self, message: str, session_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Chat with the agent - returns streaming response."""
        try:
            # Initialize or retrieve state
            if session_id and session_id in self._sessions:
                state = self._sessions[session_id]
            else:
                state = AgentState()

            # Add user message
            state.messages.append(HumanMessage(content=message))

            # Run the graph
            async for chunk in self.graph.astream(state):
                if "generate_response" in chunk:
                    # Extract the AI response
                    ai_message = chunk["generate_response"].messages[-1]
                    if isinstance(ai_message, AIMessage):
                        yield ai_message.content

            # Store state for future reference
            if session_id:
                self._sessions[session_id] = state

        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            yield f"Sorry, I encountered an error: {str(e)}"

    def get_session_state(self, session_id: str) -> Optional[AgentState]:
        """Get the current state for a session."""
        return self._sessions.get(session_id)

    def clear_session(self, session_id: str) -> None:
        """Clear a session's state."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info(f"Cleared session: {session_id}")
