"""
Simple OpenAI Integration Demo

A quick demo showing how to use the map assistant with OpenAI API.
"""

import sys
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

sys.path.insert(0, '.')
from agents.map_assistant import MapAssistantAgent


def main():
    """Main function"""
    print("\n" + "="*70)
    print("  OpenAI Map Assistant - Quick Demo")
    print("="*70)
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("\n❌ Error: OPENAI_API_KEY not configured")
        print("\nPlease add your API key to .env file:")
        print("  OPENAI_API_KEY=sk-proj-xxxxxx")
        print("\nGet your API key at: https://platform.openai.com/api-keys")
        return
    
    try:
        # Initialize OpenAI
        print("\n✅ Connecting to OpenAI API...")
        client = OpenAI(api_key=api_key)
        
        # Initialize map agent
        print("✅ Initializing Map Agent...")
        agent = MapAssistantAgent()
        
        # Get tools
        print(f"✅ Loading {len(agent.tools)} map tools...")
        tools = agent.get_available_tools()
        
        # List available tools
        print("\n📍 Available Map Tools:")
        print("-" * 70)
        for i, tool in enumerate(tools, 1):
            name = tool["function"]["name"]
            desc = tool["function"]["description"]
            print(f"  {i}. {name}: {desc}")
        
        # Create assistant
        print("\n🤖 Creating OpenAI Assistant...")
        assistant = client.beta.assistants.create(
            model="gpt-4",
            name="Map Assistant",
            description="Assistant with geocoding and routing capabilities",
            instructions="""You are a helpful map assistant. Use the available tools to help users find locations, search for places, and plan routes.""",
            tools=tools
        )
        
        print(f"✅ Assistant Created!")
        print(f"   ID: {assistant.id}")
        print(f"   Model: {assistant.model}")
        
        # Show next steps
        print("\n" + "="*70)
        print("  Next Steps")
        print("="*70)
        print("""
Your OpenAI Assistant is now ready to use!

To use it:
1. Save the Assistant ID: {}
2. Create a thread: client.beta.threads.create()
3. Add messages: client.beta.threads.messages.create(...)
4. Run the assistant: client.beta.threads.runs.create(...)
5. Handle tool calls when assistant calls map tools

Example usage:
  "Find restaurants near Times Square"
  "What's the address at coordinates (40.7128, -74.0060)?"
  "Calculate distance from NYC to LA"

Run run_with_openai.py for a complete working example!
""".format(assistant.id))
        
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  • Check that your API key is valid")
        print("  • Ensure you have API credit available")
        print("  • Verify internet connection")


if __name__ == "__main__":
    main()
