"""
OpenAI Integration - Full Assistant with Map Tools

This script creates a real OpenAI Assistant with all map server tools.
Requires OPENAI_API_KEY in .env file.
"""

import sys
import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

sys.path.insert(0, '.')
from agents.map_assistant import MapAssistantAgent


def check_api_key():
    """Verify API key is configured"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("❌ Error: OPENAI_API_KEY not configured in .env file")
        print("Please add your real API key to .env:")
        print("  OPENAI_API_KEY=sk-proj-xxxxxx")
        return None
    return api_key


def create_assistant(client, agent):
    """Create OpenAI Assistant with map tools"""
    print("\n📍 Creating OpenAI Assistant...")
    
    tools = agent.get_available_tools()
    
    assistant = client.beta.assistants.create(
        model="gpt-4",
        name="Map Assistant",
        description="A helpful assistant with access to geocoding and routing tools",
        instructions="""You are a helpful map assistant with access to powerful geocoding and routing tools.
        
You can help users with:
- Finding addresses and coordinates (geocoding)
- Searching for places (restaurants, hotels, museums, etc.)
- Planning routes between locations
- Calculating distances between multiple points
- Analyzing traffic conditions on routes

When a user asks about locations, addresses, or routing, use the appropriate tools to help them.
Always explain the results in a clear, helpful manner.""",
        tools=tools
    )
    
    print(f"✅ Assistant created!")
    print(f"   ID: {assistant.id}")
    print(f"   Model: {assistant.model}")
    print(f"   Tools: {len(assistant.tools)}")
    
    return assistant


def handle_tool_call(agent, tool_name, tool_input):
    """Execute a tool call and return the result"""
    try:
        result = agent.execute_tool(tool_name, tool_input)
        return result
    except Exception as e:
        return {"error": str(e)}


def run_assistant_query(client, agent, assistant_id, user_message):
    """Run a query through the assistant"""
    print(f"\n👤 User: {user_message}")
    print("-" * 60)
    
    # Create thread
    thread = client.beta.threads.create()
    
    # Add message
    client.beta.threads.messages.create(
        thread_id=thread.id,
        role="user",
        content=user_message
    )
    
    # Run assistant
    run = client.beta.threads.runs.create(
        thread_id=thread.id,
        assistant_id=assistant_id
    )
    
    # Wait for completion
    while True:
        run = client.beta.threads.runs.retrieve(
            thread_id=thread.id,
            run_id=run.id
        )
        
        if run.status == "completed":
            break
        elif run.status == "requires_action":
            # Process tool calls
            tool_calls = run.required_action.submit_tool_outputs.tool_calls
            tool_outputs = []
            
            for tool_call in tool_calls:
                print(f"🔧 Calling tool: {tool_call.function.name}")
                
                # Parse tool input
                import json
                tool_input = json.loads(tool_call.function.arguments)
                
                # Execute tool
                result = handle_tool_call(agent, tool_call.function.name, tool_input)
                
                tool_outputs.append({
                    "tool_call_id": tool_call.id,
                    "output": json.dumps(result)
                })
            
            # Submit tool outputs
            run = client.beta.threads.runs.submit_tool_outputs(
                thread_id=thread.id,
                run_id=run.id,
                tool_outputs=tool_outputs
            )
        else:
            time.sleep(1)
    
    # Get response
    messages = client.beta.threads.messages.list(thread_id=thread.id)
    response = messages.data[0].content[0].text
    
    print(f"\n🤖 Assistant: {response}")
    return response


def main():
    """Main function"""
    print("\n" + "="*60)
    print("  OpenAI Map Assistant Integration")
    print("="*60)
    
    # Check API key
    api_key = check_api_key()
    if not api_key:
        return
    
    # Initialize clients
    print("\n✅ Initializing OpenAI client...")
    client = OpenAI(api_key=api_key)
    
    print("✅ Initializing Map Agent...")
    agent = MapAssistantAgent()
    print(f"   Available tools: {', '.join(sorted(agent.tools.keys()))}")
    
    # Create assistant
    assistant = create_assistant(client, agent)
    
    # Example queries
    print("\n" + "="*60)
    print("  Running Example Queries")
    print("="*60)
    
    queries = [
        "Find the coordinates of the Empire State Building in New York",
        "What restaurants are near Times Square?",
        "Calculate the driving distance from New York to Los Angeles",
    ]
    
    for query in queries:
        try:
            run_assistant_query(client, agent, assistant.id, query)
        except Exception as e:
            print(f"❌ Error: {e}")
        print()
    
    # Summary
    print("="*60)
    print("✅ Integration Complete!")
    print("="*60)
    print(f"\nYour OpenAI Assistant is ready!")
    print(f"Assistant ID: {assistant.id}")
    print(f"Model: gpt-4")
    print(f"Tools: 6 (geocoding + routing)")
    print("\nYou can now use this assistant ID to:")
    print("  • Add it to your applications")
    print("  • Use it through the OpenAI API")
    print("  • Integrate it into your workflows")


if __name__ == "__main__":
    main()
