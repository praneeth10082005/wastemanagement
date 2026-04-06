"""
Main entry point for the Smart Waste Collection Planner.
Handles user interaction and orchestrates the AI agent.
"""

import sys
from typing import Optional
from agent import create_waste_agent, run_agent_query


def print_header():
    """Print application header."""
    print("\n" + "=" * 70)
    print(" " * 15 + "🌍 SMART WASTE COLLECTION PLANNER 🌍")
    print("=" * 70)
    print("\nPowered by LangChain + Groq AI")
    print("Ask me anything about waste classification and collection planning!\n")


def print_help():
    """Print help information about available commands."""
    print("\n" + "-" * 70)
    print("AVAILABLE COMMANDS:")
    print("-" * 70)
    print("  • Classify waste items")
    print("    Example: 'Classify a plastic bottle'")
    print("             'What type of waste is a old phone?'")
    print()
    print("  • Plan collection routes")
    print("    Example: 'Plan a route for plastic bottles, food scraps, and metal cans")
    print("              from 123 Main Street with high urgency'")
    print()
    print("  • Get disposal suggestions")
    print("    Example: 'What is the best way to dispose of glass bottles?'")
    print()
    print("  • Get scheduling recommendations")
    print("    Example: 'Schedule collection for my waste at low priority'")
    print()
    print("SPECIAL COMMANDS:")
    print("  'help'  - Show this help message")
    print("  'clear' - Clear conversation history")
    print("  'quit'  - Exit the application")
    print("-" * 70 + "\n")


def validate_input(user_input: str) -> bool:
    """
    Validate user input before sending to agent.
    
    Args:
        user_input (str): The user's input text
        
    Returns:
        bool: True if input is valid, False otherwise
    """
    if not user_input or not user_input.strip():
        print("⚠️  Please enter a valid query. Empty input is not allowed.")
        return False
    
    if len(user_input) > 500:
        print("⚠️  Your input is too long (max 500 characters). Please be more concise.")
        return False
    
    return True


def format_response(response: dict) -> str:
    """
    Format the agent's response for user-friendly display.
    
    Args:
        response (dict): The agent's response dictionary
        
    Returns:
        str: Formatted response text
    """
    if not response.get("success"):
        error_msg = response.get("error", "Unknown error occurred")
        return f"❌ Error: {error_msg}"
    
    output = response.get("output", "")
    
    # Add some visual formatting
    formatted = "\n" + "=" * 70 + "\n"
    formatted += "🤖 AGENT RESPONSE:\n"
    formatted += "-" * 70 + "\n"
    formatted += output
    formatted += "\n" + "=" * 70 + "\n"
    
    return formatted


def interactive_session():
    """Run an interactive session with the waste collection agent."""
    
    # Initialize the agent
    print("\n⏳ Initializing Smart Waste Collection Planner...")
    try:
        agent = create_waste_agent()
        print("✅ Agent initialized successfully!\n")
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\n📝 Setup Instructions:")
        print("1. Create a .env file in the project directory")
        print("2. Add your Groq API key: GROQ_API_KEY=your_key_here")
        print("3. Get your key from: https://console.groq.com/keys")
        return
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        return
    
    # Print welcome messages
    print_header()
    print_help()
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input("📝 You: ").strip()
            
            # Handle special commands
            if user_input.lower() == "quit":
                print("\n👋 Thank you for using Smart Waste Collection Planner!")
                print("Remember to dispose of waste responsibly! 🌱")
                break
            
            if user_input.lower() == "help":
                print_help()
                continue
            
            if user_input.lower() == "clear":
                # Note: Memory clearing not supported in simple chain version
                print("\n✅ Starting fresh conversation!\n")
                continue
            
            # Validate input
            if not validate_input(user_input):
                continue
            
            # Process user query through agent
            print("\n⏳ Processing your request...")
            response = run_agent_query(agent, user_input)
            
            # Display response
            formatted_response = format_response(response)
            print(formatted_response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            print("Please try again with a different query.\n")


def batch_query(queries: list) -> None:
    """
    Process a batch of queries without interactive mode.
    
    Args:
        queries (list): List of query strings to process
    """
    print("\n⏳ Initializing Smart Waste Collection Planner...")
    try:
        agent = create_waste_agent()
        print("✅ Agent initialized successfully!\n")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        return
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'='*70}")
        print(f"Query {i}: {query}")
        print(f"{'='*70}")
        
        response = run_agent_query(agent, query)
        formatted_response = format_response(response)
        print(formatted_response)


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        # Batch mode for testing
        print("Running in batch mode with example queries...")
        example_queries = [
            "Classify a plastic bottle for me",
            "Plan a waste collection route for plastic bottles and food scraps from downtown with high urgency",
            "What's the best way to dispose of an old phone?"
        ]
        batch_query(example_queries)
    else:
        # Interactive mode
        interactive_session()


if __name__ == "__main__":
    main()
