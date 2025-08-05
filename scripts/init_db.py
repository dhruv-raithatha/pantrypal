"""
Database initialization script for PantryPal
"""

import sys
import os
import logging
from pathlib import Path
from typing import Optional

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.models.database import create_tables, engine, SessionLocal, Recipe, MealPlan, GroceryItem
from sqlalchemy import text

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database() -> None:
    """Initialize the database and create all tables."""
    try:
        logger.info("Creating database tables...")
        create_tables()
        logger.info("Database tables created successfully!")

        # Test database connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            logger.info("Database connection test successful!")

    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


def create_sample_data() -> None:
    """Create sample data for testing and demonstration purposes."""
    db = SessionLocal()
    try:
        # Check if sample data already exists
        existing_recipes = db.query(Recipe).count()
        if existing_recipes > 0:
            logger.info("Sample data already exists, skipping...")
            return

        # Create sample recipe
        sample_recipe = Recipe(
            name="Chicken Pulao",
            ingredients=[
                "2 cups basmati rice",
                "500g chicken",
                "1 onion",
                "2 tomatoes",
                "spices",
            ],
            instructions="1. Cook rice\n2. Cook chicken with spices\n3. Combine and serve",
            cooking_time=45,
            difficulty="Medium",
            source_url="https://example.com/chicken-pulao",
        )
        db.add(sample_recipe)
        db.commit()

        # Create sample meal plan
        sample_meal_plan = MealPlan(
            recipe_id=sample_recipe.id,
            day="Monday",
            meal_time="Lunch",
            notes="Perfect for a weekday lunch",
        )
        db.add(sample_meal_plan)

        # Create sample grocery items
        sample_items = [
            GroceryItem(name="Basmati Rice", quantity="2 cups", category="Pantry"),
            GroceryItem(name="Chicken", quantity="500g", category="Meat"),
            GroceryItem(name="Onion", quantity="1 large", category="Produce"),
            GroceryItem(name="Tomatoes", quantity="2 medium", category="Produce"),
        ]

        for item in sample_items:
            db.add(item)

        db.commit()
        logger.info("Sample data created successfully!")

    except Exception as e:
        logger.error(f"Error creating sample data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def main() -> None:
    """Main function to initialize the database with tables and sample data."""
    logger.info("Starting PantryPal database initialization...")

    try:
        # Initialize database
        init_database()

        # Create sample data
        create_sample_data()

        logger.info("Database initialization completed successfully!")

    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
