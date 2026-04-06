"""
Standalone Agent setup for Smart Waste Collection Planner.
Uses direct Groq API calls without LangChain to avoid compatibility issues.
"""

import os
from typing import Any, Dict
from dotenv import load_dotenv
import groq
from tools import classify_waste, plan_collection_route

# Load environment variables from .env file
load_dotenv()


def create_waste_agent():
    """
    Create and initialize a Groq client for waste collection planning.

    Returns:
        client: Configured Groq client
    """
    # Get API key from environment
    groq_api_key = os.getenv("GROQ_API_KEY")

    if not groq_api_key:
        raise ValueError(
            "GROQ_API_KEY not found in environment variables. "
            "Please set it in the .env file or as an environment variable."
        )

    # Initialize the Groq client
    client = groq.Groq(api_key=groq_api_key)

    return client


def run_agent_query(client: Any, user_input: str) -> Dict[str, Any]:
    """
    Run a query through the waste management system using direct Groq API.

    Args:
        client: The initialized Groq client
        user_input (str): User's question or request about waste management

    Returns:
        Dict containing the response
    """
    try:
        # Analyze the user input to determine what tools to use
        waste_info = ""
        route_info = ""

        user_lower = user_input.lower()

        # Check if user is asking about waste classification
        if any(word in user_lower for word in ["classify", "what type", "waste type", "category", "sort"]):
            # Extract waste item from query
            waste_item = extract_waste_item(user_input)
            if waste_item:
                waste_info = str(classify_waste(waste_item))

        # Check if user is asking about route planning
        if any(word in user_lower for word in ["plan", "route", "collect", "pickup", "schedule", "location"]):
            # Extract parameters from query
            waste_items, location, urgency = extract_route_params(user_input)
            if waste_items or location:
                route_info = str(plan_collection_route(waste_items or "general waste", location or "user location", urgency or "medium"))

        # Create the prompt for Groq
        system_prompt = """
You are a helpful AI assistant specialized in waste management and collection planning.

Based on the user's query, provide helpful, accurate information about waste classification and collection planning.
Use the available tool information when relevant, but provide natural, conversational responses.

Available information:
- Waste Classification: {waste_info}
- Route Planning: {route_info}

Always be helpful, provide clear recommendations, and format your responses in a user-friendly manner.
""".format(waste_info=waste_info, route_info=route_info)

        # Make the API call
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            model="llama-3.1-8b-instant",  # Using a more current supported model
            temperature=0.7,
            max_tokens=2048,
        )

        response_text = chat_completion.choices[0].message.content

        return {
            "success": True,
            "output": response_text,
            "tools_used": {
                "waste_classification": bool(waste_info),
                "route_planning": bool(route_info)
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "output": f"An error occurred while processing your request: {str(e)}"
        }


def extract_waste_item(user_input: str) -> str:
    """Extract waste item from user input."""
    # Simple extraction - look for common waste items
    waste_keywords = [
        "plastic bottle", "food scraps", "old phone", "metal can", "paper", "glass",
        "plastic", "food", "phone", "metal", "cardboard", "bottle", "can", "battery"
    ]

    user_lower = user_input.lower()
    for keyword in waste_keywords:
        if keyword in user_lower:
            return keyword

    # If no specific item found, return a generic one
    return "general waste"


def extract_route_params(user_input: str) -> tuple:
    """Extract route planning parameters from user input."""
    waste_items = ""
    location = ""
    urgency = "medium"

    user_lower = user_input.lower()

    # Extract waste items
    if "plastic" in user_lower:
        waste_items += "plastic bottles, "
    if "food" in user_lower or "scraps" in user_lower:
        waste_items += "food scraps, "
    if "metal" in user_lower:
        waste_items += "metal cans, "
    if "paper" in user_lower:
        waste_items += "paper, "

    waste_items = waste_items.rstrip(", ")

    # Extract location
    if "downtown" in user_lower:
        location = "downtown"
    elif "home" in user_lower:
        location = "home"
    elif "office" in user_lower:
        location = "office"

    # Extract urgency
    if "urgent" in user_lower or "high" in user_lower:
        urgency = "high"
    elif "low" in user_lower:
        urgency = "low"

