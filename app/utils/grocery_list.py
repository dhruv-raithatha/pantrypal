"""
Grocery list generation utilities for PantryPal
"""

from typing import Dict, List, Set, Any
import re
import logging
from collections import defaultdict

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GroceryListGenerator:
    """Generate grocery lists from meal plans with intelligent categorization."""

    def __init__(self) -> None:
        """Initialize the grocery list generator with ingredient categories."""
        # Common ingredient categories
        self.categories = {
            "Produce": [
                "onion",
                "tomato",
                "potato",
                "carrot",
                "garlic",
                "ginger",
                "spinach",
                "lettuce",
            ],
            "Dairy": ["milk", "cheese", "yogurt", "butter", "cream", "eggs"],
            "Meat": ["chicken", "beef", "pork", "fish", "lamb", "turkey"],
            "Pantry": ["rice", "pasta", "flour", "sugar", "oil", "salt", "spices"],
            "Frozen": ["frozen vegetables", "frozen meat", "ice cream"],
            "Beverages": ["water", "juice", "soda", "tea", "coffee"],
            "Other": [],
        }
        logger.info("Grocery list generator initialized")

    def generate_grocery_list(self, meal_plans: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Generate grocery list from meal plans with intelligent categorization.
        
        Args:
            meal_plans: List of meal plans with recipes
            
        Returns:
            Dictionary with categories as keys and lists of items as values
        """
        try:
            all_ingredients = []

            # Extract ingredients from all meal plans
            for meal_plan in meal_plans:
                if "recipe" in meal_plan and "ingredients" in meal_plan["recipe"]:
                    all_ingredients.extend(meal_plan["recipe"]["ingredients"])

            # Process and categorize ingredients
            categorized_items = self._categorize_ingredients(all_ingredients)
            
            logger.info(f"Generated grocery list with {len(all_ingredients)} ingredients")
            return categorized_items
            
        except Exception as e:
            logger.error(f"Error generating grocery list: {str(e)}")
            return {}

    def _categorize_ingredients(self, ingredients: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Categorize ingredients into grocery store sections.
        
        Args:
            ingredients: List of ingredient strings
            
        Returns:
            Dictionary with categories and categorized items
        """
        try:
            categorized = defaultdict(list)

            for ingredient in ingredients:
                # Clean and standardize ingredient
                cleaned_ingredient = self._clean_ingredient(ingredient)

                # Find category
                category = self._find_category(cleaned_ingredient)

                # Add to categorized list
                categorized[category].append(
                    {
                        "name": cleaned_ingredient,
                        "original": ingredient,
                        "quantity": self._extract_quantity(ingredient),
                        "checked": False,
                    }
                )

            return dict(categorized)
            
        except Exception as e:
            logger.error(f"Error categorizing ingredients: {str(e)}")
            return {}

    def _clean_ingredient(self, ingredient: str) -> str:
        """
        Clean and standardize ingredient name by removing quantities and measurements.
        
        Args:
            ingredient: Raw ingredient string
            
        Returns:
            Cleaned ingredient name
        """
        try:
            # Remove quantities and measurements
            cleaned = re.sub(
                r"\d+[\/\d]*\s*(cup|tbsp|tsp|oz|g|kg|lb|ml|l)",
                "",
                ingredient,
                flags=re.IGNORECASE,
            )
            cleaned = re.sub(r"\d+\s*", "", cleaned)

            # Remove common words
            cleaned = re.sub(
                r"\b(fresh|dried|ground|minced|chopped|sliced)\b",
                "",
                cleaned,
                flags=re.IGNORECASE,
            )

            # Clean up whitespace
            cleaned = cleaned.strip().lower()

            return cleaned
            
        except Exception as e:
            logger.error(f"Error cleaning ingredient '{ingredient}': {str(e)}")
            return ingredient.strip().lower()

    def _find_category(self, ingredient: str) -> str:
        """
        Find the appropriate category for an ingredient.
        
        Args:
            ingredient: Cleaned ingredient name
            
        Returns:
            Category name for the ingredient
        """
        try:
            ingredient_lower = ingredient.lower()

            for category, keywords in self.categories.items():
                for keyword in keywords:
                    if keyword in ingredient_lower:
                        return category

            return "Other"
            
        except Exception as e:
            logger.error(f"Error finding category for '{ingredient}': {str(e)}")
            return "Other"

    def _extract_quantity(self, ingredient: str) -> str:
        """
        Extract quantity information from ingredient string.
        
        Args:
            ingredient: Raw ingredient string
            
        Returns:
            Extracted quantity string
        """
        try:
            # Look for common quantity patterns
            quantity_patterns = [
                r"\d+[\/\d]*\s*(cup|tbsp|tsp|oz|g|kg|lb|ml|l)",
                r"\d+\s*(piece|slice|clove|bunch|head)",
                r"\d+\s*-\s*\d+",  # ranges like "2-3"
            ]

            for pattern in quantity_patterns:
                match = re.search(pattern, ingredient, re.IGNORECASE)
                if match:
                    return match.group()

            return "1"
            
        except Exception as e:
            logger.error(f"Error extracting quantity from '{ingredient}': {str(e)}")
            return "1"

    def merge_grocery_lists(
        self, lists: List[Dict[str, List[Dict[str, Any]]]]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Merge multiple grocery lists into a single organized list.
        
        Args:
            lists: List of grocery list dictionaries
            
        Returns:
            Merged grocery list dictionary
        """
        try:
            merged = defaultdict(list)

            for grocery_list in lists:
                for category, items in grocery_list.items():
                    merged[category].extend(items)

            # Combine duplicate items
            for category in merged:
                merged[category] = self._combine_duplicates(merged[category])

            logger.info(f"Merged {len(lists)} grocery lists")
            return dict(merged)
            
        except Exception as e:
            logger.error(f"Error merging grocery lists: {str(e)}")
            return {}

    def _combine_duplicates(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Combine duplicate items and sum quantities.
        
        Args:
            items: List of grocery items
            
        Returns:
            List with duplicates combined
        """
        try:
            item_dict: Dict[str, Dict[str, Any]] = {}

            for item in items:
                name = item["name"]
                if name in item_dict:
                    # Combine quantities (simplified)
                    item_dict[name][
                        "quantity"
                    ] = f"{item_dict[name]['quantity']} + {item['quantity']}"
                else:
                    item_dict[name] = item.copy()

            return list(item_dict.values())
            
        except Exception as e:
            logger.error(f"Error combining duplicates: {str(e)}")
            return items
