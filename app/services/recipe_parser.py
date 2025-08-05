"""
Recipe parsing service for PantryPal
"""

import re
import json
from typing import Dict, List, Optional, Any
import requests
from bs4 import BeautifulSoup
import yt_dlp
import openai
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")


class RecipeParser:
    """Service for parsing recipes from various sources with LLM enhancement."""

    def __init__(self) -> None:
        """Initialize the recipe parser with OpenAI client."""
        try:
            self.openai_client = openai.OpenAI()
            logger.info("Recipe parser initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing recipe parser: {str(e)}")
            raise

    def parse_youtube_recipe(self, url: str) -> Dict[str, Any]:
        """
        Parse recipe from YouTube video using yt-dlp and LLM extraction.
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary containing parsed recipe information
            
        Raises:
            Exception: If parsing fails
        """
        try:
            logger.info(f"Parsing YouTube recipe from: {url}")
            
            # Extract video information
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get("title", "")
                description = info.get("description", "")

            # Use LLM to extract recipe from video description
            recipe_data = self._extract_recipe_with_llm(
                f"Title: {title}\n\nDescription: {description}",
                source_type="YouTube video",
            )

            result = {
                "name": recipe_data.get("name", title),
                "ingredients": recipe_data.get("ingredients", []),
                "instructions": recipe_data.get("instructions", []),
                "cooking_time": recipe_data.get("cooking_time"),
                "difficulty": recipe_data.get("difficulty"),
                "source_url": url,
            }
            
            logger.info(f"Successfully parsed YouTube recipe: {result['name']}")
            return result

        except Exception as e:
            logger.error(f"Error parsing YouTube recipe: {str(e)}")
            raise Exception(f"Error parsing YouTube recipe: {str(e)}")

    def parse_blog_recipe(self, url: str) -> Dict[str, Any]:
        """
        Parse recipe from blog/website using BeautifulSoup and LLM extraction.
        
        Args:
            url: Blog/website URL
            
        Returns:
            Dictionary containing parsed recipe information
            
        Raises:
            Exception: If parsing fails
        """
        try:
            logger.info(f"Parsing blog recipe from: {url}")
            
            # Fetch webpage content
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            # Parse HTML content
            soup = BeautifulSoup(response.content, "html.parser")

            # Extract text content
            text_content = soup.get_text()

            # Use LLM to extract recipe from webpage content
            recipe_data = self._extract_recipe_with_llm(
                text_content, source_type="blog/website"
            )

            result = {
                "name": recipe_data.get("name", "Unknown Recipe"),
                "ingredients": recipe_data.get("ingredients", []),
                "instructions": recipe_data.get("instructions", []),
                "cooking_time": recipe_data.get("cooking_time"),
                "difficulty": recipe_data.get("difficulty"),
                "source_url": url,
            }
            
            logger.info(f"Successfully parsed blog recipe: {result['name']}")
            return result

        except Exception as e:
            logger.error(f"Error parsing blog recipe: {str(e)}")
            raise Exception(f"Error parsing blog recipe: {str(e)}")

    def _extract_recipe_with_llm(self, content: str, source_type: str) -> Dict[str, Any]:
        """
        Use LLM to extract recipe information from content.
        
        Args:
            content: Raw content to extract recipe from
            source_type: Type of source (YouTube, blog, etc.)
            
        Returns:
            Dictionary containing extracted recipe information
        """
        try:
            prompt = f"""
            Extract recipe information from the following {source_type} content.
            
            Content:
            {content[:4000]}  # Limit content length
            
            Please extract and return a JSON object with the following structure:
            {{
                "name": "Recipe name",
                "ingredients": ["ingredient 1", "ingredient 2", ...],
                "instructions": ["step 1", "step 2", ...],
                "cooking_time": "estimated time in minutes",
                "difficulty": "Easy/Medium/Hard"
            }}
            
            If you cannot extract complete recipe information, return as much as possible.
            """

            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that extracts recipe information from various sources.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
            )

            # Parse LLM response
            response_text = response.choices[0].message.content

            # Try to extract JSON from response
            try:
                # Find JSON in response
                if response_text:
                    json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
                    if json_match:
                        recipe_data = json.loads(json_match.group())
                    else:
                        # Fallback: create basic structure
                        recipe_data = {
                            "name": "Extracted Recipe",
                            "ingredients": [],
                            "instructions": [],
                            "cooking_time": None,
                            "difficulty": "Medium",
                        }
                else:
                    # Fallback: create basic structure
                    recipe_data = {
                        "name": "Extracted Recipe",
                        "ingredients": [],
                        "instructions": [],
                        "cooking_time": None,
                        "difficulty": "Medium",
                    }
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                logger.warning("Failed to parse JSON from LLM response")
                recipe_data = {
                    "name": "Extracted Recipe",
                    "ingredients": [],
                    "instructions": [],
                    "cooking_time": None,
                    "difficulty": "Medium",
                }

            logger.info(f"Extracted recipe data: {recipe_data}")
            return recipe_data

        except Exception as e:
            # Return fallback data if LLM fails
            logger.error(f"Error extracting recipe with LLM: {str(e)}")
            return {
                "name": "Recipe",
                "ingredients": [],
                "instructions": [],
                "cooking_time": None,
                "difficulty": "Medium",
            }

    def validate_recipe_data(self, recipe_data: Dict[str, Any]) -> bool:
        """
        Validate extracted recipe data for completeness.
        
        Args:
            recipe_data: Dictionary containing recipe information
            
        Returns:
            True if recipe data is valid, False otherwise
        """
        try:
            required_fields = ["name", "ingredients", "instructions"]

            for field in required_fields:
                if field not in recipe_data or not recipe_data[field]:
                    logger.warning(f"Missing required field: {field}")
                    return False

            logger.info("Recipe data validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating recipe data: {str(e)}")
            return False
