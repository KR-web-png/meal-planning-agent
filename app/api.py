"""Main FastAPI application for the meal planning agent."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager

from agent.schemas import UserMessage, AgentResponse
from agent.memory import conversation_memory
from agent.conversation_manager import ConversationManager
from agent.decision_engine import DecisionEngine, AgentAction
from agent.goal_analyzer import GoalAnalyzer
from agent.llm.gemini_client import GeminiClient
from agent.rag.vector_store import VectorStore
from agent.rag.retriever import RAGRetriever
from agent.rag.knowledge_base import initialize_knowledge_base
from agent.tools.meal_planner import MealPlanner
from agent.tools.explanation_generator import ExplanationGenerator
from agent.tools.calendar_service import CalendarService
from agent.tools.notification_service import NotificationService, NotificationType
from agent.tools.uber_eats_service import UberEatsService
from agent.state import ConversationPhase
from agent.utils import format_meal_plan_for_display
from agent.meal_order_storage import meal_order_storage
from config import settings


# Global instances (initialized in lifespan)
llm_client: GeminiClient = None
rag_retriever: RAGRetriever = None
meal_planner: MealPlanner = None
conversation_manager: ConversationManager = None
decision_engine: DecisionEngine = None
explanation_generator: ExplanationGenerator = None
calendar_service: CalendarService = None
notification_service: NotificationService = None
uber_eats_service: UberEatsService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - startup and shutdown."""
    # Startup
    global llm_client, rag_retriever, meal_planner, conversation_manager
    global decision_engine, explanation_generator, calendar_service, notification_service, uber_eats_service
    
    print("🚀 Initializing Meal Planning Agent...")
    
    # Initialize LLM client
    llm_client = GeminiClient()
    
    # Check Gemini API health
    is_healthy = await llm_client.check_health()
    if not is_healthy:
        print("⚠️  Warning: Pollinations API not available. Please check your API key.")
    else:
        print("✅ Pollinations API connected (using Gemini model)")
    
    # Initialize RAG system
    vector_store = VectorStore()
    initialize_knowledge_base(vector_store)
    rag_retriever = RAGRetriever(vector_store)
    print(f"✅ RAG system initialized with {rag_retriever.get_document_count()} documents")
    
    # Initialize tools
    meal_planner = MealPlanner(llm_client, rag_retriever)
    explanation_generator = ExplanationGenerator()
    
    # Initialize calendar service (if enabled)
    if settings.google_calendar_enabled:
        try:
            calendar_service = CalendarService(
                credentials_path=settings.google_credentials_path,
                token_path=settings.google_token_path
            )
            print("✅ Google Calendar service initialized")
        except Exception as e:
            print(f"⚠️  Warning: Could not initialize Google Calendar: {e}")
            calendar_service = None
    
    # Initialize notification service
    if settings.notifications_enabled:
        notification_service = NotificationService()
        notification_service.start()
        print("✅ Notification service started")
    
    # Initialize managers with LLM client for intent extraction
    conversation_manager = ConversationManager(llm_client=llm_client)
    decision_engine = DecisionEngine()
    
    # Initialize Uber Eats service
    uber_eats_service = UberEatsService(llm_client, rag_retriever)
    print("✅ Uber Eats service initialized")
    
    print("✅ All systems initialized")
    print(f"🌐 Server starting on {settings.app_host}:{settings.app_port}")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Meal Planning Agent...")
    if notification_service:
        notification_service.stop()


# Create FastAPI app
app = FastAPI(
    title="Meal Planning AI Agent",
    description="Production-grade conversational RAG-based AI agent for personalized meal planning",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request logging middleware
from fastapi import Request
import time
import logging

logger = logging.getLogger("uvicorn.access")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"📨 {request.method} {request.url.path}")
    
    response = await call_next(request)
    duration = time.time() - start_time
    
    logger.info(f"✅ {request.method} {request.url.path} - {response.status_code} ({duration:.2f}s)")
    
    return response

# Serve static files for frontend
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# Get the frontend directory path
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

# Serve the frontend
@app.get("/app")
async def serve_frontend():
    """Serve the frontend HTML."""
    return FileResponse(os.path.join(frontend_dir, "index.html"))


@app.get("/")
async def root():
    """Root endpoint - health check."""
    return {
        "message": "Meal Planning AI Agent",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check endpoint."""
    gemini_healthy = await llm_client.check_health()
    rag_ready = rag_retriever.is_ready()
    
    return {
        "status": "healthy" if (gemini_healthy and rag_ready) else "degraded",
        "llm_service": "pollinations.ai",
        "model": "gemini" if gemini_healthy else "unavailable",
        "rag_documents": rag_retriever.get_document_count(),
        "active_sessions": conversation_memory.get_active_session_count()
    }


@app.get("/order/{meal_id}", response_class=HTMLResponse)
async def serve_meal_order_page(meal_id: str):
    """Serve custom meal order landing page.
    
    Args:
        meal_id: Unique meal suggestion ID
        
    Returns:
        HTML page with meal details and ordering options
    """
    # Get meal data from storage
    meal_data = meal_order_storage.get_meal(meal_id)
    
    if not meal_data:
        return HTMLResponse(content="""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Meal Not Found</title>
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body { font-family: Arial, sans-serif; text-align: center; padding: 50px; background: #f5f5f5; }
                    .error { color: #e74c3c; }
                </style>
            </head>
            <body>
                <h1 class="error">❌ Meal Not Found</h1>
                <p>This meal suggestion has expired or doesn't exist.</p>
                <p>Please go back to the chat and request a new suggestion.</p>
            </body>
            </html>
        """, status_code=404)
    
    # Generate the meal order page HTML
    html_content = generate_meal_order_html(meal_data)
    return HTMLResponse(content=html_content)


@app.post("/chat", response_model=AgentResponse)
async def chat(user_message: UserMessage) -> AgentResponse:
    """Main chat endpoint for conversational interaction.
    
    Args:
        user_message: User message with session_id and message content
        
    Returns:
        AgentResponse with reply and optional meal plan
    """
    try:
        # Get or create session
        state = conversation_memory.get_or_create_session(user_message.session_id)
        
        print(f"\n{'='*60}")
        print(f"📨 NEW CHAT REQUEST")
        print(f"Session ID: {user_message.session_id}")
        print(f"Message: '{user_message.message}'")
        print(f"Current Phase: {state.phase}")
        print(f"Has meal plan: {state.last_meal_plan is not None}")
        print(f"{'='*60}\n")
        
        # Process message through conversation manager (now async with LLM intent extraction)
        state, response, needs_more_info = await conversation_manager.process_user_message(
            state, user_message.message
        )
        
        # Decide action
        action = decision_engine.decide_action(state)
        
        # Handle different actions
        if action == AgentAction.GENERATE_PLAN:
            # Store total duration
            state.total_duration_days = state.preferences.plan_duration_days
            state.current_week = 1
            
            # Generate only 7 days for this week
            original_duration = state.preferences.plan_duration_days
            state.preferences.plan_duration_days = 7
            
            # Generate meal plan
            meal_plan = await generate_meal_plan(state)
            
            # Restore original duration
            state.preferences.plan_duration_days = original_duration
            
            # Store meal plan in state for potential calendar creation and future weeks
            state.last_meal_plan = meal_plan
            state.weekly_meal_plans = [meal_plan]
            
            # Update state to awaiting calendar confirmation
            state.update_phase(ConversationPhase.AWAITING_CALENDAR_CONFIRMATION)
            
            # Create week info message
            total_weeks = (state.total_duration_days + 6) // 7  # Round up
            week_info = f"\n\nThis is a **{state.total_duration_days}-day plan**. Here's **Week 1** (7 days). After completing this week, just ask me for the next week's plan!\n"
            
            state.add_message("agent", "Here's your personalized meal plan!" + week_info)
            
            # Generate tips (no need for formatted plan text since it's in the calendar)
            tips = explanation_generator.generate_tips(state.preferences)
            tips_text = "**💡 Tips for Success:**\n" + "\n".join(f"• {tip}" for tip in tips)
            
            # Ask about calendar integration
            calendar_prompt = ""
            print(f"🔍 Calendar service available: {calendar_service is not None}")
            print(f"🔍 Calendar enabled: {settings.google_calendar_enabled}")
            print(f"🔍 Notification service available: {notification_service is not None}")
            print(f"🔍 Notifications enabled: {settings.notifications_enabled}")
            
            if settings.google_calendar_enabled and calendar_service:
                calendar_prompt = "\n\n📅 **Would you like me to add these meals to your Google Calendar with reminders?**\n\nReply with:\n• **'yes, from now'** - Start from the next upcoming meal today\n• **'yes, from tomorrow'** - Start from breakfast tomorrow\n• **'no'** - Skip calendar integration"
                print("✅ Added Google Calendar prompt")
            elif settings.notifications_enabled and notification_service:
                calendar_prompt = "\n\n🔔 **Would you like me to set up meal preparation reminders?**\n\nJust reply with **'yes'** or **'no'**."
                print("✅ Added notification prompt")
            else:
                print("⚠️ No calendar or notification prompt added")
            
            response = week_info + "\n" + tips_text + calendar_prompt
            
            print(f"📝 Response length: {len(response)}")
            print(f"📝 Response includes calendar prompt: {'yes' in response.lower() or 'no' in response.lower()}")
            
            # Save state
            conversation_memory.update_session(state)
            
            return AgentResponse(
                session_id=user_message.session_id,
                message=response,
                needs_more_info=True,  # Waiting for calendar response
                meal_plan=meal_plan
            )
        
        elif action == AgentAction.CONTINUE_CONVERSATION and state.phase == ConversationPhase.AWAITING_CALENDAR_CONFIRMATION:
            # Use LLM to understand user's intent for calendar integration
            user_response = user_message.message.lower().strip()
            print(f"\n{'='*60}")
            print(f"🔍 CALENDAR CONFIRMATION PHASE")
            print(f"{'='*60}")
            print(f"User message: '{user_message.message}'")
            print(f"Has meal plan: {state.last_meal_plan is not None}")
            
            # Use LLM to analyze intent
            intent_prompt = f"""Analyze this user response to determine their intent about adding meals to Google Calendar.

User was asked: "Would you like me to add these meals to your Google Calendar with reminders?"

User's response: "{user_message.message}"

Respond with ONLY a JSON object (no markdown, no explanations):
{{
    "wants_calendar": true or false,
    "start_timing": "now" or "tomorrow",
    "confidence": "high" or "low"
}}

Examples:
- "yes from now" → {{"wants_calendar": true, "start_timing": "now", "confidence": "high"}}
- "yes please" → {{"wants_calendar": true, "start_timing": "tomorrow", "confidence": "high"}}
- "no thanks" → {{"wants_calendar": false, "start_timing": "tomorrow", "confidence": "high"}}
- "make the schedule starting today" → {{"wants_calendar": true, "start_timing": "now", "confidence": "high"}}
- "add to calendar from tomorrow" → {{"wants_calendar": true, "start_timing": "tomorrow", "confidence": "high"}}"""

            try:
                intent_response = await llm_client.generate(intent_prompt, temperature=0.1, max_tokens=100)
                print(f"LLM Intent Response: {intent_response}")
                
                # Extract JSON from response
                import json
                import re
                json_match = re.search(r'\{[^}]+\}', intent_response)
                if json_match:
                    intent = json.loads(json_match.group())
                    wants_calendar = intent.get('wants_calendar', False)
                    start_from_now = intent.get('start_timing', 'tomorrow') == 'now'
                    print(f"Parsed intent - Wants calendar: {wants_calendar}, Start from now: {start_from_now}")
                else:
                    # Fallback to simple keyword check
                    wants_calendar = 'yes' in user_response or 'ok' in user_response or 'sure' in user_response
                    start_from_now = 'now' in user_response or 'today' in user_response
                    print(f"Fallback parsing - Wants calendar: {wants_calendar}, Start from now: {start_from_now}")
            except Exception as e:
                print(f"Error parsing intent: {e}")
                # Fallback to simple keyword check
                wants_calendar = 'yes' in user_response or 'ok' in user_response or 'sure' in user_response
                start_from_now = 'now' in user_response or 'today' in user_response
            
            print(f"Final decision - Wants calendar: {wants_calendar}, Start from now: {start_from_now}")
            print(f"{'='*60}\n")
            
            if wants_calendar and state.last_meal_plan:
                # Add calendar events and notifications
                from datetime import datetime, timedelta
                import traceback
                calendar_events_created = False
                notifications_scheduled = False
                
                # Determine start date based on user preference
                now = datetime.now()
                
                if start_from_now:
                    # Start from today, but skip past meals
                    start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                    response = f"Great! I'll add your meals starting from the next upcoming meal today ({now.strftime('%I:%M %p')})...\n\n"
                else:
                    # Start from tomorrow
                    start_date = now + timedelta(days=1)
                    start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
                    response = "Great! I'll add your meals starting from tomorrow...\n\n"
                
                if calendar_service and settings.google_calendar_enabled:
                    try:
                        print(f"📅 Creating calendar events starting from {start_date.strftime('%Y-%m-%d')}...")
                        print(f"📅 Skip past meals: {start_from_now}")
                        print(f"📅 Current time: {now if start_from_now else 'N/A'}")
                        print(f"📅 Meal plan has {len(state.last_meal_plan.get('days', []))} days")
                        
                        events = calendar_service.create_meal_plan_reminders(
                            state.last_meal_plan,
                            start_date=start_date,
                            default_prep_times=settings.default_prep_times,
                            skip_past_meals=start_from_now,
                            current_time=now if start_from_now else None
                        )
                        calendar_events_created = len(events) > 0
                        print(f"✅ Created {len(events)} calendar events")
                        print(f"📋 Event IDs: {[e.get('id', 'unknown')[:8] for e in events[:5]]}")
                        
                        if calendar_events_created:
                            start_msg = "starting from the next meal" if start_from_now else "starting tomorrow"
                            response += f"✅ Added {len(events)} reminders to your Google Calendar {start_msg}!\n"
                        else:
                            # All today's meals have passed, regenerate plan for full 7 days from tomorrow
                            if start_from_now:
                                print("⚠️ All today's meals have passed, regenerating plan for tomorrow...")
                                tomorrow_start = now + timedelta(days=1)
                                tomorrow_start = tomorrow_start.replace(hour=0, minute=0, second=0, microsecond=0)
                                
                                # Regenerate a fresh 7-day meal plan starting tomorrow
                                print("📝 Generating new 7-day meal plan starting tomorrow...")
                                from agent.decision_engine import generate_meal_plan as gen_plan
                                new_meal_plan = await gen_plan(state)
                                state.last_meal_plan = new_meal_plan
                                
                                events = calendar_service.create_meal_plan_reminders(
                                    state.last_meal_plan,
                                    start_date=tomorrow_start,
                                    default_prep_times=settings.default_prep_times,
                                    skip_past_meals=False,
                                    current_time=None
                                )
                                calendar_events_created = len(events) > 0
                                
                                if calendar_events_created:
                                    response += f"✅ All today's meals have passed, so I've scheduled {len(events)} reminders for a fresh 7-day plan starting tomorrow!\n"
                                else:
                                    response += "⚠️ No calendar events were created. Please check the logs.\n"
                            else:
                                response += "⚠️ No calendar events were created. All meals may have already passed.\n"
                    except Exception as e:
                        print(f"❌ Could not create calendar events: {e}")
                        print(f"Full traceback: {traceback.format_exc()}")
                        response += f"⚠️ Could not add to Google Calendar. Error: {str(e)}\n"
                
                if notification_service and settings.notifications_enabled:
                    try:
                        # Use the same date logic as calendar events
                        # If all today's meals passed and we're starting tomorrow, use tomorrow's date
                        notification_start_date = start_date
                        if not calendar_events_created and start_from_now:
                            # All today's meals passed, start notifications from tomorrow
                            notification_start_date = now + timedelta(days=1)
                            notification_start_date = notification_start_date.replace(hour=0, minute=0, second=0, microsecond=0)
                        
                        print(f"🔔 Scheduling notifications starting from {notification_start_date.strftime('%Y-%m-%d')}...")
                        result = await notification_service.schedule_meal_plan_reminders(
                            state.last_meal_plan,
                            start_date=notification_start_date,
                            default_prep_times=settings.default_prep_times,
                            notification_type=NotificationType.CONSOLE
                        )
                        notifications_scheduled = result.get('count', 0) > 0
                        print(f"✅ Scheduled {result.get('count', 0)} notifications")
                        if notifications_scheduled:
                            # Determine the correct message based on when reminders start
                            if notification_start_date.date() > now.date():
                                response += f"✅ Scheduled {result['count']} meal preparation reminders starting tomorrow!\n"
                            else:
                                response += f"✅ Scheduled {result['count']} meal preparation reminders starting from the next meal!\n"
                    except Exception as e:
                        print(f"❌ Could not schedule notifications: {e}")
                        print(f"Full traceback: {traceback.format_exc()}")
                
                if calendar_events_created or notifications_scheduled:
                    response += "\nYou'll receive reminders before each meal to start preparing. Good luck with your meal plan! 🍽️"
                else:
                    response += "\n⚠️ No reminders could be scheduled. All meal times may have already passed for today. Try creating a new meal plan for tomorrow."
                
                # Ask about Uber Eats ordering
                response += "\n\n🛵 **Would you like to order a meal from Uber Eats?**\n\nI can suggest restaurant meals that align with your goals and help you place an order!\n\nReply with **'yes'** if you'd like a suggestion, or **'no'** to skip."
                
                # Update phase to await Uber Eats confirmation
                state.update_phase(ConversationPhase.AWAITING_UBER_EATS_CONFIRMATION)
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=False
                )
            else:
                # User declined calendar integration OR no meal plan available
                if not state.last_meal_plan:
                    response = "I don't have a meal plan ready yet. Please tell me your goals and preferences first, and I'll create one for you! 😊"
                    state.update_phase(ConversationPhase.FOLLOW_UP)
                else:
                    # Skip to Uber Eats question
                    response = "No problem! Your meal plan is ready to use.\n\n🛵 **Would you like to order a meal from Uber Eats?**\n\nI can suggest restaurant meals that align with your goals and help you place an order!\n\nReply with **'yes'** if you'd like a suggestion, or **'no'** to skip."
                    state.update_phase(ConversationPhase.AWAITING_UBER_EATS_CONFIRMATION)
                
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=False
                )
        
        elif action == AgentAction.CONTINUE_CONVERSATION and state.phase == ConversationPhase.AWAITING_UBER_EATS_CONFIRMATION:
            # User responding to Uber Eats ordering question
            user_response = user_message.message.lower().strip()
            wants_uber_eats = any(word in user_response for word in ['yes', 'sure', 'ok', 'yeah', 'yep', 'please'])
            
            if wants_uber_eats:
                # Ask for user location
                response = "Great! To suggest restaurants near you, I need to know your location.\n\n📍 **Please provide your city or zip code:**"
                state.update_phase(ConversationPhase.AWAITING_USER_LOCATION)
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=True
                )
            else:
                # User declined Uber Eats
                response = "No problem! Feel free to ask me anything else about nutrition or meal planning! 😊"
                state.update_phase(ConversationPhase.FOLLOW_UP)
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=False
                )
        
        elif action == AgentAction.CONTINUE_CONVERSATION and state.phase == ConversationPhase.AWAITING_USER_LOCATION:
            # User provided location
            state.user_location = user_message.message.strip()
            
            # Generate restaurant meal suggestion
            meal_suggestion = await uber_eats_service.suggest_restaurant_meal(
                preferences=state.preferences,
                location=state.user_location,
                previous_suggestions=state.previous_restaurant_suggestions
            )
            
            # Store suggestion
            state.current_restaurant_suggestion = meal_suggestion
            state.previous_restaurant_suggestions.append(meal_suggestion['name'])
            
            # Format response
            response = uber_eats_service.format_meal_suggestion_message(meal_suggestion)
            
            state.update_phase(ConversationPhase.AWAITING_MEAL_FEEDBACK)
            state.add_message("agent", response)
            conversation_memory.update_session(state)
            
            return AgentResponse(
                session_id=user_message.session_id,
                message=response,
                needs_more_info=True
            )
        
        elif action == AgentAction.CONTINUE_CONVERSATION and state.phase == ConversationPhase.AWAITING_MEAL_FEEDBACK:
            # User responding to meal suggestion
            user_response = user_message.message.lower().strip()
            wants_to_order = any(phrase in user_response for phrase in ['order', 'yes', 'like', 'good', 'perfect', 'great'])
            wants_different = any(phrase in user_response for phrase in ['different', 'another', 'no', 'else', 'other'])
            
            if wants_to_order and not wants_different:
                # User wants to order this meal
                meal_name = state.current_restaurant_suggestion['name']
                uber_url = state.current_restaurant_suggestion['uber_eats_url']
                
                response = f"Perfect! 🎉\n\n**To order your {meal_name}:**\n\n1. Click this link: {uber_url}\n2. Browse restaurants offering this meal\n3. Add to cart and checkout\n\nEnjoy your meal! Feel free to ask me for more suggestions anytime. 😊"
                
                state.update_phase(ConversationPhase.FOLLOW_UP)
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=False
                )
            elif wants_different:
                # User wants a different suggestion
                meal_suggestion = await uber_eats_service.suggest_restaurant_meal(
                    preferences=state.preferences,
                    location=state.user_location,
                    previous_suggestions=state.previous_restaurant_suggestions
                )
                
                # Store new suggestion
                state.current_restaurant_suggestion = meal_suggestion
                state.previous_restaurant_suggestions.append(meal_suggestion['name'])
                
                # Format response
                response = "Sure! Here's another option:\n\n" + uber_eats_service.format_meal_suggestion_message(meal_suggestion)
                
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=True
                )
            else:
                # Unclear response
                response = "I'm not sure what you'd like to do. Would you like to:\n• **Order this meal** - Reply 'yes' or 'order'\n• **See a different suggestion** - Reply 'different' or 'another'\n• **Skip ordering** - Reply 'no thanks'"
                
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=True
                )
        
        elif action == AgentAction.CONTINUE_CONVERSATION and state.phase == ConversationPhase.FOLLOW_UP:
            # Use LLM to detect user intent
            intent_prompt = f"""Analyze the user's message and determine their intent.

User message: "{user_message.message}"

Respond with ONLY ONE of these exact words:
- ORDER_FOOD (if user wants to order restaurant/delivery food)
- NEXT_WEEK (if user wants next week's meal plan)
- GENERAL (for any other question or conversation)

Intent:"""
            
            intent_response = await llm_client.generate(intent_prompt, max_tokens=10)
            detected_intent = intent_response.strip().upper()
            
            if "ORDER" in detected_intent:
                # User wants to order restaurant food - transition to Uber Eats flow
                response = "Great! I can help you order a restaurant meal from Uber Eats that aligns with your goals.\n\n🛵 **Would you like me to suggest a meal for you?**\n\nReply with **'yes'** to get a personalized suggestion!"
                state.update_phase(ConversationPhase.AWAITING_UBER_EATS_CONFIRMATION)
                
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=True
                )
            
            if "NEXT" in detected_intent and state.current_week < (state.total_duration_days // 7):
                # Generate next week
                state.current_week += 1
                
                # Temporarily set duration to 7 days
                original_duration = state.preferences.plan_duration_days
                state.preferences.plan_duration_days = 7
                
                # Generate meal plan for next week
                meal_plan = await generate_meal_plan(state)
                
                # Restore original duration
                state.preferences.plan_duration_days = original_duration
                
                # Store the plan
                state.last_meal_plan = meal_plan
                state.weekly_meal_plans.append(meal_plan)
                
                # Transition to awaiting calendar confirmation
                state.update_phase(ConversationPhase.AWAITING_CALENDAR_CONFIRMATION)
                
                total_weeks = (state.total_duration_days + 6) // 7
                week_info = f"Here's **Week {state.current_week}** of your {state.total_duration_days}-day plan!\n"
                
                # Ask about calendar
                calendar_prompt = ""
                if settings.google_calendar_enabled and calendar_service:
                    calendar_prompt = f"\n\n📅 **Would you like me to add Week {state.current_week} to your Google Calendar?**\n\nReply with **'yes'** or **'no'**."
                
                response = week_info + calendar_prompt
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=True,
                    meal_plan=meal_plan
                )
            else:
                # Regular follow-up conversation
                state.add_message("agent", response)
                conversation_memory.update_session(state)
                
                return AgentResponse(
                    session_id=user_message.session_id,
                    message=response,
                    needs_more_info=needs_more_info
                )
        
        else:
            # Regular conversation (asking questions, clarifying, etc.)
            state.add_message("agent", response)
            conversation_memory.update_session(state)
            
            return AgentResponse(
                session_id=user_message.session_id,
                message=response,
                needs_more_info=needs_more_info
            )
    
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


async def generate_meal_plan(state):
    """Generate meal plan using RAG and LLM.
    
    Args:
        state: Current conversation state
        
    Returns:
        Meal plan dictionary
    """
    # Get RAG query
    rag_query = decision_engine.get_rag_query(state)
    
    # Retrieve relevant context
    retrieved_context = []
    if rag_query:
        retrieved_context = rag_retriever.retrieve_as_context(rag_query)
    
    # Generate meal plan
    meal_plan = await meal_planner.generate_meal_plan(
        state.preferences,
        retrieved_context
    )
    
    return meal_plan


@app.post("/reset-session")
async def reset_session(session_id: str):
    """Reset a conversation session.
    
    Args:
        session_id: Session to reset
        
    Returns:
        Confirmation message
    """
    deleted = conversation_memory.delete_session(session_id)
    
    if deleted:
        return {"message": f"Session {session_id} has been reset"}
    else:
        return {"message": f"Session {session_id} not found"}


@app.get("/session/{session_id}")
async def get_session_info(session_id: str):
    """Get information about a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Session information
    """
    state = conversation_memory.get_session(session_id)
    
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": state.session_id,
        "phase": state.phase,
        "created_at": state.created_at.isoformat(),
        "updated_at": state.updated_at.isoformat(),
        "message_count": len(state.conversation_history),
        "has_goal": state.preferences.goal is not None,
        "ready_to_plan": state.is_ready_to_plan()
    }


@app.post("/test-calendar")
async def test_calendar(session_id: str):
    """Test calendar creation for a session's meal plan.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Calendar creation result
    """
    state = conversation_memory.get_session(session_id)
    
    if not state:
        return {"error": "Session not found"}
    
    if not state.last_meal_plan:
        return {"error": "No meal plan found in session"}
    
    from datetime import datetime, timedelta
    
    now = datetime.now()
    tomorrow = now + timedelta(days=1)
    tomorrow = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
    
    if calendar_service and settings.google_calendar_enabled:
        try:
            events = calendar_service.create_meal_plan_reminders(
                state.last_meal_plan,
                start_date=tomorrow,
                default_prep_times=settings.default_prep_times,
                skip_past_meals=False,
                current_time=None
            )
            
            return {
                "success": True,
                "events_created": len(events),
                "event_ids": [e.get('id') for e in events],
                "message": f"Created {len(events)} calendar events starting tomorrow"
            }
        except Exception as e:
            import traceback
            return {
                "success": False,
                "error": str(e),
                "traceback": traceback.format_exc()
            }
    else:
        return {"error": "Calendar service not available"}


@app.get("/notifications/scheduled")
async def get_scheduled_notifications():
    """Get all scheduled notifications.
    
    Returns:
        List of scheduled notifications
    """
    if not notification_service:
        raise HTTPException(status_code=503, detail="Notification service not available")
    
    notifications = notification_service.get_scheduled_notifications()
    return {
        "count": len(notifications),
        "notifications": notifications
    }


@app.post("/notifications/cancel/{job_id}")
async def cancel_notification(job_id: str):
    """Cancel a scheduled notification.
    
    Args:
        job_id: ID of the notification to cancel
        
    Returns:
        Confirmation message
    """
    if not notification_service:
        raise HTTPException(status_code=503, detail="Notification service not available")
    
    success = notification_service.cancel_notification(job_id)
    
    if success:
        return {"message": f"Notification {job_id} cancelled successfully"}
    else:
        raise HTTPException(status_code=404, detail="Notification not found")


@app.post("/calendar/enable")
async def enable_calendar():
    """Enable Google Calendar integration.
    
    Returns:
        Status message
    """
    global calendar_service
    
    if calendar_service:
        return {"message": "Calendar service already enabled"}
    
    try:
        calendar_service = CalendarService(
            credentials_path=settings.google_credentials_path,
            token_path=settings.google_token_path
        )
        return {"message": "Calendar service enabled successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to enable calendar: {str(e)}")


def generate_meal_order_html(meal_data: dict) -> str:
    """Generate beautiful HTML for meal order landing page.
    
    Args:
        meal_data: Meal suggestion data
        
    Returns:
        Complete HTML page as string
    """
    from urllib.parse import quote_plus
    
    # Extract meal details
    meal_name = meal_data.get('name', 'Delicious Meal')
    description = meal_data.get('description', '')
    calories = meal_data.get('calories', 'N/A')
    protein = meal_data.get('protein_g', 'N/A')
    carbs = meal_data.get('carbs_g', 'N/A')
    fats = meal_data.get('fat_g', 'N/A')
    why_fits = meal_data.get('why_it_fits', 'It aligns with your nutritional goals')
    location = meal_data.get('location', '')
    
    # Generate platform URLs
    encoded_meal = quote_plus(meal_name)
    
    # Uber Eats URL
    uber_eats_url = f"https://www.ubereats.com/search?q={encoded_meal}"
    
    # PickMe Food URL (Sri Lanka)
    pickme_url = f"https://pickme.lk/food?search={encoded_meal}"
    
    # WhatsApp message template
    whatsapp_text = quote_plus(f"Hi! I'd like to order: {meal_name}")
    whatsapp_url = f"https://wa.me/?text={whatsapp_text}"
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{meal_name} - Order Now</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', 'Arial', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            
            .container {{
                max-width: 600px;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                overflow: hidden;
                animation: slideUp 0.5s ease-out;
            }}
            
            @keyframes slideUp {{
                from {{
                    opacity: 0;
                    transform: translateY(30px);
                }}
                to {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}
            
            .header {{
                background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            
            .header h1 {{
                font-size: 28px;
                margin-bottom: 8px;
            }}
            
            .header p {{
                opacity: 0.9;
                font-size: 14px;
            }}
            
            .meal-icon {{
                font-size: 48px;
                margin-bottom: 10px;
            }}
            
            .content {{
                padding: 30px;
            }}
            
            .meal-title {{
                font-size: 24px;
                font-weight: 700;
                color: #111827;
                margin-bottom: 12px;
            }}
            
            .meal-description {{
                color: #6b7280;
                line-height: 1.6;
                margin-bottom: 24px;
                font-size: 15px;
            }}
            
            .nutrition-grid {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 12px;
                margin-bottom: 24px;
            }}
            
            .nutrition-item {{
                background: #f9fafb;
                border-radius: 12px;
                padding: 16px 12px;
                text-align: center;
            }}
            
            .nutrition-value {{
                font-size: 20px;
                font-weight: 700;
                color: #10b981;
                display: block;
                margin-bottom: 4px;
            }}
            
            .nutrition-label {{
                font-size: 12px;
                color: #6b7280;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            .why-fits {{
                background: #ecfdf5;
                border-left: 4px solid #10b981;
                padding: 16px;
                border-radius: 8px;
                margin-bottom: 24px;
            }}
            
            .why-fits-label {{
                font-size: 12px;
                font-weight: 600;
                color: #059669;
                text-transform: uppercase;
                margin-bottom: 8px;
            }}
            
            .why-fits-text {{
                color: #065f46;
                line-height: 1.6;
                font-size: 14px;
            }}
            
            .order-section {{
                margin-top: 30px;
            }}
            
            .order-title {{
                font-size: 18px;
                font-weight: 600;
                color: #111827;
                margin-bottom: 16px;
                text-align: center;
            }}
            
            .platform-buttons {{
                display: flex;
                flex-direction: column;
                gap: 12px;
            }}
            
            .platform-btn {{
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 12px;
                padding: 16px 24px;
                border-radius: 12px;
                text-decoration: none;
                font-weight: 600;
                font-size: 16px;
                transition: all 0.2s;
                border: none;
                cursor: pointer;
            }}
            
            .uber-eats {{
                background: #000000;
                color: white;
            }}
            
            .uber-eats:hover {{
                background: #1a1a1a;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            }}
            
            .pickme {{
                background: #f59e0b;
                color: white;
            }}
            
            .pickme:hover {{
                background: #d97706;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
            }}
            
            .whatsapp {{
                background: #25d366;
                color: white;
            }}
            
            .whatsapp:hover {{
                background: #128c7e;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(37, 211, 102, 0.3);
            }}
            
            .platform-icon {{
                font-size: 24px;
            }}
            
            .location-info {{
                background: #f3f4f6;
                padding: 12px;
                border-radius: 8px;
                text-align: center;
                margin-top: 20px;
                font-size: 14px;
                color: #6b7280;
            }}
            
            .location-info strong {{
                color: #374151;
            }}
            
            @media (max-width: 640px) {{
                .nutrition-grid {{
                    grid-template-columns: repeat(2, 1fr);
                }}
                
                .header h1 {{
                    font-size: 24px;
                }}
                
                .meal-title {{
                    font-size: 20px;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="meal-icon">🍽️</div>
                <h1>Your Personalized Meal</h1>
                <p>Ready to order? Choose your preferred platform below</p>
            </div>
            
            <div class="content">
                <h2 class="meal-title">{meal_name}</h2>
                <p class="meal-description">{description}</p>
                
                <div class="nutrition-grid">
                    <div class="nutrition-item">
                        <span class="nutrition-value">{calories}</span>
                        <span class="nutrition-label">Calories</span>
                    </div>
                    <div class="nutrition-item">
                        <span class="nutrition-value">{protein}g</span>
                        <span class="nutrition-label">Protein</span>
                    </div>
                    <div class="nutrition-item">
                        <span class="nutrition-value">{carbs}g</span>
                        <span class="nutrition-label">Carbs</span>
                    </div>
                    <div class="nutrition-item">
                        <span class="nutrition-value">{fats}g</span>
                        <span class="nutrition-label">Fats</span>
                    </div>
                </div>
                
                <div class="why-fits">
                    <div class="why-fits-label">✅ Why This Meal?</div>
                    <div class="why-fits-text">{why_fits}</div>
                </div>
                
                <div class="order-section">
                    <h3 class="order-title">🛵 Order This Meal Now</h3>
                    
                    <div class="platform-buttons">
                        <a href="{uber_eats_url}" class="platform-btn uber-eats" target="_blank">
                            <span class="platform-icon">🚗</span>
                            <span>Order on Uber Eats</span>
                        </a>
                        
                        <a href="{pickme_url}" class="platform-btn pickme" target="_blank">
                            <span class="platform-icon">🛺</span>
                            <span>Order on PickMe Food</span>
                        </a>
                        
                        <a href="{whatsapp_url}" class="platform-btn whatsapp" target="_blank">
                            <span class="platform-icon">💬</span>
                            <span>Order via WhatsApp</span>
                        </a>
                    </div>
                    
                    {f'<div class="location-info">📍 Delivery to: <strong>{location}</strong></div>' if location else ''}
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.api:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
