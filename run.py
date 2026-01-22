"""Script to run the meal planning agent server."""

import uvicorn
from config import settings

if __name__ == "__main__":
    print("=" * 60)
    print("🍽️  MEAL PLANNING AI AGENT")
    print("=" * 60)
    print(f"Starting server on {settings.app_host}:{settings.app_port}")
    print(f"Using model: {settings.gemini_model}")
    print(f"Log level: {settings.log_level}")
    print("=" * 60)
    
    uvicorn.run(
        "app.api:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
        log_level=settings.log_level.lower(),
        access_log=True  # Enable access logs to see HTTP requests
    )
