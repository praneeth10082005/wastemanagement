"""
Custom tools for waste management and route planning.
These tools are used by the LangChain agent to classify waste and plan collection routes.
"""

from typing import Dict, Any
from enum import Enum


class WasteType(Enum):
    """Enum for waste types and their classifications."""
    ORGANIC = "organic"
    PLASTIC = "plastic"
    METAL = "metal"
    PAPER = "paper"
    GLASS = "glass"
    ELECTRONIC = "electronic"
    HAZARDOUS = "hazardous"
    UNKNOWN = "unknown"


def classify_waste(waste_item: str) -> Dict[str, Any]:
    """
    Classify waste items into appropriate categories.
    
    Args:
        waste_item (str): Description of the waste item to classify
        
    Returns:
        Dict containing waste type, disposal method, and processing time
    """
    waste_item_lower = waste_item.lower()
    
    # Mapping of waste items to waste types
    classification_rules = {
        "organic": ["food", "leaf", "grass", "vegetable", "fruit", "compost", "garden"],
        "plastic": ["plastic", "bottle", "bag", "cup", "fork", "spoon", "wrapper", "container"],
        "metal": ["metal", "aluminum", "can", "tin", "steel", "iron", "copper"],
        "paper": ["paper", "newspaper", "cardboard", "box", "magazine", "document", "letter"],
        "glass": ["glass", "bottle", "jar", "window", "mirror"],
        "electronic": ["electronic", "phone", "computer", "laptop", "tv", "monitor", "keyboard", "mouse"],
        "hazardous": ["chemical", "paint", "oil", "battery", "acid", "toxic", "medicine", "drug"],
    }
    
    # Determine waste type
    detected_type = WasteType.UNKNOWN
    for waste_type, keywords in classification_rules.items():
        if any(keyword in waste_item_lower for keyword in keywords):
            detected_type = WasteType[waste_type.upper()]
            break
    
    # Define disposal methods for each waste type
    disposal_methods = {
        WasteType.ORGANIC: {
            "method": "Composting",
            "location": "Community composting facility or green bin",
            "time_estimate": "2-3 hours"
        },
        WasteType.PLASTIC: {
            "method": "Recycling",
            "location": "Plastic recycling center",
            "time_estimate": "1-2 hours"
        },
        WasteType.METAL: {
            "method": "Recycling/Scrap collection",
            "location": "Metal recycling facility or scrap yard",
            "time_estimate": "1-2 hours"
        },
        WasteType.PAPER: {
            "method": "Recycling",
            "location": "Paper recycling center or paper bin",
            "time_estimate": "30 minutes - 1 hour"
        },
        WasteType.GLASS: {
            "method": "Recycling",
            "location": "Glass recycling center",
            "time_estimate": "1 hour"
        },
        WasteType.ELECTRONIC: {
            "method": "E-waste recycling",
            "location": "Electronic waste disposal center",
            "time_estimate": "3-4 hours"
        },
        WasteType.HAZARDOUS: {
            "method": "Special hazardous waste handling",
            "location": "Hazardous waste disposal facility",
            "time_estimate": "2-3 hours"
        },
        WasteType.UNKNOWN: {
            "method": "Manual inspection and separation",
            "location": "Waste sorting facility",
            "time_estimate": "1-2 hours"
        }
    }
    
    disposal = disposal_methods.get(detected_type, disposal_methods[WasteType.UNKNOWN])
    
    return {
        "waste_type": detected_type.value,
        "disposal_method": disposal["method"],
        "location": disposal["location"],
        "processing_time": disposal["time_estimate"],
        "confidence": "high" if detected_type != WasteType.UNKNOWN else "low"
    }


def plan_collection_route(
    waste_items: str,
    location: str,
    urgency: str
) -> Dict[str, Any]:
    """
    Plan a waste collection route based on items, location, and urgency.
    
    Args:
        waste_items (str): Comma-separated list of waste items
        location (str): Current location for pickup
        urgency (str): Urgency level (low, medium, high)
        
    Returns:
        Dict containing collection plan, priority, and recommended action
    """
    # Parse waste items
    items = [item.strip() for item in waste_items.split(",")]
    
    # Classify each item
    classified_items = []
    facilities_needed = set()
    total_time = 0
    
    for item in items:
        classification = classify_waste(item)
        classified_items.append(classification)
        facilities_needed.add(classification["location"])
        # Extract numeric value from time estimate (take max)
        time_str = classification["processing_time"].split("-")
        max_time = int(time_str[-1].split()[0])
        total_time = max(total_time, max_time)
    
    # Determine priority based on urgency and waste type
    urgency_priority = {
        "low": 1,
        "medium": 2,
        "high": 3
    }
    priority_score = urgency_priority.get(urgency.lower(), 1)
    
    # Check if hazardous waste (increases priority)
    has_hazardous = any(item["waste_type"] == "hazardous" for item in classified_items)
    if has_hazardous:
        priority_score = max(priority_score, 3)
    
    # Build collection plan
    plan_steps = []
    plan_steps.append(f"1. Current Location: {location}")
    plan_steps.append(f"2. Items to Collect: {', '.join(items)}")
    plan_steps.append(f"3. Unique Facilities Needed: {len(facilities_needed)}")
    
    for i, facility in enumerate(facilities_needed, 1):
        plan_steps.append(f"   - Facility {i}: {facility}")
    
    # Scheduling recommendation
    if priority_score == 3:
        schedule = "URGENT - Within 2 hours"
    elif priority_score == 2:
        schedule = "MEDIUM - Within 4 hours"
    else:
        schedule = "LOW - Within 24 hours"
    
    return {
        "collection_plan": "\n".join(plan_steps),
        "priority_level": priority_score,
        "estimated_total_time": f"{total_time} hours",
        "recommended_schedule": schedule,
        "classified_items": classified_items,
        "number_of_stops": len(facilities_needed),
        "special_notes": "Hazardous waste detected - use protective equipment" if has_hazardous else "No special handling required"
    }
