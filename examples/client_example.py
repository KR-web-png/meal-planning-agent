"""
Example script demonstrating how to interact with the meal planning agent.
"""

import asyncio
import httpx


BASE_URL = "http://localhost:8000"
SESSION_ID = "demo_session_123"


async def send_message(message: str) -> dict:
    """Send a message to the agent and get response.
    
    Args:
        message: User message
        
    Returns:
        Agent response dictionary
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_id": SESSION_ID,
                "message": message
            }
        )
        response.raise_for_status()
        return response.json()


async def check_health() -> dict:
    """Check agent health status.
    
    Returns:
        Health status dictionary
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        response.raise_for_status()
        return response.json()


async def reset_session() -> dict:
    """Reset the conversation session.
    
    Returns:
        Reset confirmation
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/reset-session",
            params={"session_id": SESSION_ID}
        )
        response.raise_for_status()
        return response.json()


async def example_conversation():
    """Run an example conversation with the agent."""
    
    print("🔍 Checking agent health...")
    health = await check_health()
    print(f"Health Status: {health}\n")
    
    if health["status"] != "healthy":
        print("⚠️  Agent is not healthy. Please check Ollama and RAG system.")
        return
    
    print("=" * 60)
    print("Starting Conversation Example")
    print("=" * 60)
    
    # Example conversation flow
    messages = [
        "I want to lose weight",
        "1800 calories per day",
        "3 days",
        "I'm vegetarian"
    ]
    
    for user_msg in messages:
        print(f"\n👤 User: {user_msg}")
        
        response = await send_message(user_msg)
        
        print(f"\n🤖 Agent: {response['message']}")
        
        # If meal plan is generated, show it
        if response.get("meal_plan"):
            print("\n📋 Meal Plan Generated!")
            print("(Full meal plan available in response['meal_plan'])")
        
        # Add small delay for readability
        await asyncio.sleep(1)
    
    print("\n" + "=" * 60)
    print("Conversation Complete")
    print("=" * 60)
    
    # Reset session for next run
    print("\n🔄 Resetting session...")
    await reset_session()
    print("✅ Session reset complete")


async def quick_meal_plan():
    """Quick example that provides all info upfront."""
    
    print("\n" + "=" * 60)
    print("Quick Meal Plan Example")
    print("=" * 60)
    
    message = """I want to build muscle. 
    My target is 3000 calories per day.
    I need a 5-day meal plan.
    I'm allergic to nuts.
    I prefer chicken and rice."""
    
    print(f"\n👤 User: {message}")
    
    response = await send_message(message)
    
    print(f"\n🤖 Agent: {response['message'][:200]}...")
    
    if response.get("meal_plan"):
        meal_plan = response["meal_plan"]
        print(f"\n✅ Generated {meal_plan.get('total_days', 'N/A')}-day meal plan")
        print(f"   Goal: {meal_plan.get('goal', 'N/A')}")
        print(f"   Total meals: {sum(len(day.get('meals', [])) for day in meal_plan.get('days', []))}")
    
    # Reset
    await reset_session()
    print("\n✅ Session reset")


async def main():
    """Main entry point."""
    print("🍽️  Meal Planning Agent - Example Client\n")
    
    try:
        # Run example conversation
        await example_conversation()
        
        # Wait a bit
        await asyncio.sleep(2)
        
        # Run quick example
        await quick_meal_plan()
        
    except httpx.HTTPError as e:
        print(f"\n❌ Error communicating with agent: {e}")
        print("Make sure the agent is running: python run.py")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
