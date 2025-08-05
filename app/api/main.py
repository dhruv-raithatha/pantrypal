"""
PantryPal - FastAPI Backend
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Dict, List, Optional, Any, AsyncGenerator
from dotenv import load_dotenv
import logging
from app.services.agent import PantryPalAgent

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="PantryPal API",
    description="AI-powered meal planning assistant API",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models
class Recipe(BaseModel):
    """Recipe model for API requests and responses."""
    id: Optional[int] = None
    name: str
    ingredients: List[str]
    instructions: str
    cooking_time: Optional[int] = None
    difficulty: Optional[str] = None
    source_url: Optional[str] = None


class MealPlan(BaseModel):
    """Meal plan model for API requests and responses."""
    id: Optional[int] = None
    recipe_id: int
    day: str
    meal_time: str
    notes: Optional[str] = None


class GroceryItem(BaseModel):
    """Grocery item model for API requests and responses."""
    name: str
    quantity: str
    category: str
    checked: bool = False


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    session_id: str


# Sample data (replace with database)
recipes: List[Recipe] = []
meal_plans: List[MealPlan] = []
grocery_items: List[GroceryItem] = []

# Initialize agent
agent = PantryPalAgent()


@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint returning API information."""
    return {"message": "Welcome to PantryPal API!", "version": "1.0.0"}


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}


# Recipe endpoints
@app.get("/recipes", response_model=List[Recipe])
async def get_recipes() -> List[Recipe]:
    """Get all recipes from the database."""
    try:
        return recipes
    except Exception as e:
        logger.error(f"Error retrieving recipes: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/recipes", response_model=Recipe)
async def create_recipe(recipe: Recipe) -> Recipe:
    """Create a new recipe in the database."""
    try:
        recipe.id = len(recipes) + 1
        recipes.append(recipe)
        logger.info(f"Created recipe: {recipe.name}")
        return recipe
    except Exception as e:
        logger.error(f"Error creating recipe: {str(e)}")
        raise HTTPException(status_code=500, detail="Error creating recipe")


@app.get("/recipes/{recipe_id}", response_model=Recipe)
async def get_recipe(recipe_id: int) -> Recipe:
    """Get a specific recipe by ID."""
    try:
        for recipe in recipes:
            if recipe.id == recipe_id:
                return recipe
        raise HTTPException(status_code=404, detail="Recipe not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving recipe {recipe_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Meal planning endpoints
@app.get("/meal-plans", response_model=List[MealPlan])
async def get_meal_plans() -> List[MealPlan]:
    """Get all meal plans from the database."""
    try:
        return meal_plans
    except Exception as e:
        logger.error(f"Error retrieving meal plans: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/meal-plans", response_model=MealPlan)
async def create_meal_plan(meal_plan: MealPlan) -> MealPlan:
    """Create a new meal plan in the database."""
    try:
        meal_plan.id = len(meal_plans) + 1
        meal_plans.append(meal_plan)
        logger.info(f"Created meal plan for {meal_plan.day} {meal_plan.meal_time}")
        return meal_plan
    except Exception as e:
        logger.error(f"Error creating meal plan: {str(e)}")
        raise HTTPException(status_code=500, detail="Error creating meal plan")


@app.get("/meal-plans/weekly")
async def get_weekly_meal_plans() -> Dict[str, Dict[str, Optional[MealPlan]]]:
    """Get weekly meal plan summary organized by day and meal time."""
    try:
        weekly_plans = {}
        days = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ]

        for day in days:
            weekly_plans[day] = {"Breakfast": None, "Lunch": None, "Dinner": None}

        for plan in meal_plans:
            if plan.day in weekly_plans:
                weekly_plans[plan.day][plan.meal_time] = plan

        return weekly_plans
    except Exception as e:
        logger.error(f"Error retrieving weekly meal plans: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Grocery list endpoints
@app.get("/grocery-list", response_model=List[GroceryItem])
async def get_grocery_list() -> List[GroceryItem]:
    """Get the current grocery list."""
    try:
        return grocery_items
    except Exception as e:
        logger.error(f"Error retrieving grocery list: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/grocery-list", response_model=GroceryItem)
async def add_grocery_item(item: GroceryItem) -> GroceryItem:
    """Add an item to the grocery list."""
    try:
        grocery_items.append(item)
        logger.info(f"Added grocery item: {item.name}")
        return item
    except Exception as e:
        logger.error(f"Error adding grocery item: {str(e)}")
        raise HTTPException(status_code=500, detail="Error adding grocery item")


@app.post("/grocery-list/generate")
async def generate_grocery_list() -> Dict[str, str]:
    """Generate grocery list from weekly meal plan using AI."""
    try:
        # This would use LLM to extract ingredients from planned recipes
        logger.info("Grocery list generation requested")
        return {"message": "Grocery list generation coming soon!"}
    except Exception as e:
        logger.error(f"Error generating grocery list: {str(e)}")
        raise HTTPException(status_code=500, detail="Error generating grocery list")


# Recipe parsing endpoints
@app.post("/recipes/parse-youtube")
async def parse_youtube_recipe(url: str) -> Dict[str, str]:
    """Parse recipe from YouTube video URL."""
    try:
        # This would use yt-dlp and LLM to extract recipe
        logger.info(f"YouTube recipe parsing requested for: {url}")
        return {"message": "YouTube recipe parsing coming soon!", "url": url}
    except Exception as e:
        logger.error(f"Error parsing YouTube recipe: {str(e)}")
        raise HTTPException(status_code=500, detail="Error parsing YouTube recipe")


@app.post("/recipes/parse-blog")
async def parse_blog_recipe(url: str) -> Dict[str, str]:
    """Parse recipe from blog/website URL."""
    try:
        # This would use BeautifulSoup and LLM to extract recipe
        logger.info(f"Blog recipe parsing requested for: {url}")
        return {"message": "Blog recipe parsing coming soon!", "url": url}
    except Exception as e:
        logger.error(f"Error parsing blog recipe: {str(e)}")
        raise HTTPException(status_code=500, detail="Error parsing blog recipe")


# Chat endpoints
@app.post("/chat")
async def chat_with_agent(request: ChatRequest) -> StreamingResponse:
    """Chat with the PantryPal agent using streaming responses."""
    try:
        # Generate a session ID if not provided
        session_id = request.session_id or f"session_{len(getattr(agent, '_sessions', {})) + 1}"

        # Get streaming response from agent
        async def generate_response() -> AsyncGenerator[str, None]:
            try:
                async for chunk in agent.chat(request.message, session_id):
                    yield f"data: {chunk}\n\n"
            except Exception as e:
                logger.error(f"Error in chat stream: {str(e)}")
                yield f"data: Sorry, I encountered an error: {str(e)}\n\n"

        return StreamingResponse(
            generate_response(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream",
            },
        )
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@app.get("/chat/session/{session_id}")
async def get_session_state(session_id: str) -> Dict[str, Any]:
    """Get the current state of a chat session."""
    try:
        state = agent.get_session_state(session_id)
        if state:
            return {"session_id": session_id, "state": state.to_dict()}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Error retrieving session: {str(e)}"
        )


@app.delete("/chat/session/{session_id}")
async def clear_session(session_id: str) -> Dict[str, str]:
    """Clear a chat session and its associated state."""
    try:
        agent.clear_session(session_id)
        logger.info(f"Cleared session: {session_id}")
        return {"message": "Session cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing session {session_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
