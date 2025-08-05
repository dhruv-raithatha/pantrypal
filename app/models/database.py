"""
PantryPal Database Models
"""

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    ForeignKey,
    JSON,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from datetime import datetime
import os
import logging
from typing import Optional, Generator, TYPE_CHECKING
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://username:password@localhost:5432/pantrypal"
)

# Create engine
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class
Base = declarative_base()

# Type checking imports
if TYPE_CHECKING:
    from sqlalchemy.orm import DeclarativeBase
    Base = DeclarativeBase


class Recipe(Base):  # type: ignore
    """Recipe model for storing recipe information."""

    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    ingredients = Column(JSON, nullable=False)  # Store as JSON array
    instructions = Column(Text, nullable=False)
    cooking_time = Column(Integer)  # in minutes
    difficulty = Column(String)  # Easy, Medium, Hard
    source_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    meal_plans = relationship("MealPlan", back_populates="recipe")


class MealPlan(Base):  # type: ignore
    """Meal plan model for scheduling meals."""

    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False)
    day = Column(String, nullable=False)  # Monday, Tuesday, etc.
    meal_time = Column(String, nullable=False)  # Breakfast, Lunch, Dinner
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    recipe = relationship("Recipe", back_populates="meal_plans")


class GroceryItem(Base):  # type: ignore
    """Grocery item model for shopping lists."""

    __tablename__ = "grocery_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(String, nullable=False)
    category = Column(String, nullable=False)  # Produce, Dairy, Meat, etc.
    checked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(Base):  # type: ignore
    """User model for future authentication and user management."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Database dependency
def get_db() -> Generator[Session, None, None]:
    """Database session dependency for FastAPI dependency injection."""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


# Create all tables
def create_tables() -> None:
    """Create all database tables if they don't exist."""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully!")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
        raise
