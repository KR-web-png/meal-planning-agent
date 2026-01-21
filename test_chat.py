"""
Interactive test client for the meal planning agent.
Run this to have a conversation with the agent.
"""

import asyncio
import httpx
import sys


BASE_URL = "http://localhost:8000"
SESSION_ID = "test_session_001"


async def send_message(message: str) -> dict:
    """Send a message to the agent and get response."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/chat",
                json={
                    "session_id": SESSION_ID,
                    "message": message
                }
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            print(f"❌ HTTP Error: {e.response.status_code}")
            print(f"Response: {e.response.text}")
            return None
        except Exception as e:
            print(f"❌ Error: {e}")
            return None


async def interactive_chat():
    """Run an interactive chat session."""
    
    print("=" * 70)
    print("🍽️  MEAL PLANNING AGENT - Interactive Chat")
    print("=" * 70)
    print("\nType 'quit' or 'exit' to end the conversation")
    print("Type 'reset' to start a new conversation")
    print("=" * 70)
    
    # Check if server is running
    try:
        async with httpx.AsyncClient() as client:
            await client.get(f"{BASE_URL}/health")
    except Exception:
        print("\n❌ Error: Cannot connect to server!")
        print("Please make sure the server is running with: python run.py")
        return
    
    print("\n✅ Connected to agent!\n")
    
    while True:
        try:
            # Get user input
            user_input = input("\n👤 You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit']:
                print("\n👋 Goodbye!")
                break
            
            if user_input.lower() == 'reset':
                async with httpx.AsyncClient() as client:
                    await client.post(f"{BASE_URL}/reset-session", params={"session_id": SESSION_ID})
                print("🔄 Session reset! Starting fresh conversation.")
                continue
            
            # Send message
            print("\n⏳ Agent is thinking...")
            response = await send_message(user_input)
            
            if response is None:
                print("❌ Failed to get response from agent")
                continue
            
            # Display agent response
            print(f"\n🤖 Agent: {response['message']}")
            
            # Show if meal plan was generated
            if response.get('meal_plan'):
                print("\n" + "=" * 70)
                print("📋 MEAL PLAN GENERATED!")
                print("=" * 70)
                meal_plan = response['meal_plan']
                print(f"Total days: {meal_plan.get('total_days', 'N/A')}")
                print(f"Goal: {meal_plan.get('goal', 'N/A')}")
                print("\nCheck the response above for full details!")
            
            # Show status
            if response.get('needs_more_info'):
                print("\n💬 Waiting for your response...")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")


def main():
    """Main entry point."""
    try:
        asyncio.run(interactive_chat())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")


if __name__ == "__main__":
    main()
