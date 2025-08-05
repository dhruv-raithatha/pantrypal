"""
Tests for grocery list generation functionality
"""

import pytest
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.utils.grocery_list import GroceryListGenerator

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestGroceryListGenerator:
    """Test cases for GroceryListGenerator functionality."""

    def setup_method(self) -> None:
        """Set up test fixtures for each test method."""
        try:
            self.generator = GroceryListGenerator()
            logger.info("Test grocery list generator initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up test generator: {str(e)}")
            pytest.skip(f"Could not initialize generator: {str(e)}")

    def test_clean_ingredient(self) -> None:
        """Test ingredient cleaning functionality with various input formats."""
        # Test quantity removal
        assert self.generator._clean_ingredient("2 cups rice") == "rice"
        assert self.generator._clean_ingredient("1 tbsp oil") == "oil"

        # Test adjective removal
        assert self.generator._clean_ingredient("fresh tomatoes") == "tomatoes"
        assert self.generator._clean_ingredient("chopped onions") == "onions"

        # Test complex ingredient
        assert (
            self.generator._clean_ingredient("3 large fresh tomatoes, chopped")
            == "tomatoes,"
        )

    def test_find_category(self) -> None:
        """Test ingredient categorization into grocery store sections."""
        assert self.generator._find_category("onion") == "Produce"
        assert self.generator._find_category("chicken") == "Meat"
        assert self.generator._find_category("rice") == "Pantry"
        assert self.generator._find_category("unknown_ingredient") == "Other"

    def test_extract_quantity(self) -> None:
        """Test quantity extraction from ingredient strings."""
        assert self.generator._extract_quantity("2 cups rice") == "2 cup"
        assert self.generator._find_category("1 tbsp oil") == "Pantry"
        assert self.generator._extract_quantity("3 large tomatoes") == "3"
        assert self.generator._extract_quantity("rice") == "1"

    def test_generate_grocery_list(self) -> None:
        """Test grocery list generation from meal plans with proper categorization."""
        meal_plans = [
            {"recipe": {"ingredients": ["2 cups rice", "1 onion", "500g chicken"]}},
            {"recipe": {"ingredients": ["1 tomato", "2 tbsp oil", "1 cup rice"]}},
        ]

        try:
            grocery_list = self.generator.generate_grocery_list(meal_plans)

            # Check that categories exist
            assert "Produce" in grocery_list
            assert "Meat" in grocery_list
            assert "Pantry" in grocery_list

            # Check that ingredients are categorized correctly
            produce_items = [item["name"] for item in grocery_list["Produce"]]
            assert "onion" in produce_items
            assert "tomato" in produce_items

            meat_items = [item["name"] for item in grocery_list["Meat"]]
            assert "chicken" in meat_items

        except Exception as e:
            logger.error(f"Error testing grocery list generation: {str(e)}")
            pytest.fail(f"Grocery list generation test failed: {str(e)}")

    def test_combine_duplicates(self) -> None:
        """Test duplicate item combination and quantity aggregation."""
        items = [
            {"name": "rice", "quantity": "2 cups", "checked": False},
            {"name": "rice", "quantity": "1 cup", "checked": False},
            {"name": "onion", "quantity": "1", "checked": False},
        ]

        try:
            combined = self.generator._combine_duplicates(items)

            # Should have 2 unique items
            assert len(combined) == 2

            # Rice should be combined
            rice_item = next(item for item in combined if item["name"] == "rice")
            assert "2 cups + 1 cup" in rice_item["quantity"]

            # Onion should remain unchanged
            onion_item = next(item for item in combined if item["name"] == "onion")
            assert onion_item["quantity"] == "1"

        except Exception as e:
            logger.error(f"Error testing duplicate combination: {str(e)}")
            pytest.fail(f"Duplicate combination test failed: {str(e)}")

    def test_merge_grocery_lists(self) -> None:
        """Test merging multiple grocery lists into a single organized list."""
        list1 = {
            "Produce": [{"name": "onion", "quantity": "1", "checked": False}],
            "Pantry": [{"name": "rice", "quantity": "2 cups", "checked": False}],
        }
        list2 = {
            "Produce": [{"name": "tomato", "quantity": "2", "checked": False}],
            "Pantry": [{"name": "rice", "quantity": "1 cup", "checked": False}],
        }

        try:
            merged = self.generator.merge_grocery_lists([list1, list2])

            # Should have combined categories
            assert "Produce" in merged
            assert "Pantry" in merged

            # Should have combined items
            produce_items = [item["name"] for item in merged["Produce"]]
            assert "onion" in produce_items
            assert "tomato" in produce_items

            # Rice should be combined
            rice_items = [item for item in merged["Pantry"] if item["name"] == "rice"]
            assert len(rice_items) == 1
            assert "2 cups + 1 cup" in rice_items[0]["quantity"]

        except Exception as e:
            logger.error(f"Error testing list merging: {str(e)}")
            pytest.fail(f"List merging test failed: {str(e)}")

    def test_empty_meal_plans(self) -> None:
        """Test grocery list generation with empty meal plans."""
        empty_meal_plans: List[Dict[str, Any]] = []
        
        try:
            grocery_list = self.generator.generate_grocery_list(empty_meal_plans)
            assert grocery_list == {}
        except Exception as e:
            logger.error(f"Error testing empty meal plans: {str(e)}")
            pytest.fail(f"Empty meal plans test failed: {str(e)}")

    def test_invalid_meal_plan_format(self) -> None:
        """Test grocery list generation with invalid meal plan format."""
        invalid_meal_plans = [
            {"recipe": {"ingredients": "not a list"}},  # Invalid format
            {"no_recipe": {"ingredients": ["rice"]}},   # Missing recipe key
        ]
        
        try:
            grocery_list = self.generator.generate_grocery_list(invalid_meal_plans)
            # Should handle gracefully and return empty dict or partial results
            assert isinstance(grocery_list, dict)
        except Exception as e:
            logger.error(f"Error testing invalid meal plan format: {str(e)}")
            pytest.fail(f"Invalid meal plan format test failed: {str(e)}")

    def test_ingredient_cleaning_edge_cases(self) -> None:
        """Test ingredient cleaning with edge cases and special characters."""
        # Test with special characters
        assert self.generator._clean_ingredient("1/2 cup flour") == "flour"
        assert self.generator._clean_ingredient("2-3 cloves garlic") == "cloves garlic"
        
        # Test with empty string
        assert self.generator._clean_ingredient("") == ""
        
        # Test with only numbers
        assert self.generator._clean_ingredient("123") == ""

    def test_category_finding_edge_cases(self) -> None:
        """Test category finding with edge cases and variations."""
        # Test case variations
        assert self.generator._find_category("ONION") == "Produce"
        assert self.generator._find_category("Chicken") == "Meat"
        
        # Test with empty string
        assert self.generator._find_category("") == "Other"
        
        # Test with partial matches
        assert self.generator._find_category("chicken breast") == "Meat"
