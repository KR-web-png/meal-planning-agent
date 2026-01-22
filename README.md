# Meal Planning AI Agent

A production-grade conversational RAG-based AI agent for personalized diet-based meal planning. Built with clean architecture, modular design, and real-world AI agent best practices.

## 🎯 Features

- **Conversational Interface**: Natural language interaction with intelligent question flow
- **Goal-Based Planning**: Supports weight loss, muscle gain, health, sports performance, and lifestyle goals
- **RAG (Retrieval-Augmented Generation)**: Grounds responses in nutrition knowledge to prevent hallucination
- **Cloud LLM**: Uses Pollinations.ai (Gemini) for powerful AI capabilities
- **Dietary Restrictions**: Handles vegetarian, vegan, gluten-free, keto, and custom restrictions
- **Allergen Awareness**: Respects food allergies and preferences
- **Multi-Day Planning**: Generates structured meal plans for 1-30 days
- **Google Calendar Integration**: Automatic meal reminders synced to your calendar
- **Notification System**: Meal preparation reminders via APScheduler
- **Uber Eats Integration**: AI-powered restaurant meal suggestions with direct ordering links
- **Explanation System**: Provides reasoning for each meal choice

## 🏗️ Architecture

```
agent/
├── conversation_manager.py  # Orchestrates conversation flow
├── goal_analyzer.py         # Extracts goals from natural language
├── decision_engine.py       # Determines agent actions
├── memory.py                # In-memory session storage
├── state.py                 # Conversation state management
├── schemas.py               # Pydantic data models
├── utils.py                 # Utility functions
├── rag/
│   ├── retriever.py         # RAG document retrieval
│   ├── vector_store.py      # ChromaDB integration
│   └── knowledge_base.py    # Nutrition knowledge
├── llm/
│   └── ollama_client.py     # Ollama API client
└── tools/
    ├── meal_planner.py           # Meal plan generation
    ├── ingredient_filter.py      # Ingredient validation
    ├── explanation_generator.py  # Natural language explanations
    ├── calendar_service.py       # Google Calendar integration
    ├── notification_service.py   # Meal reminders
    └── uber_eats_service.py      # Restaurant ordering
```

### Design Principles

- **Clean Architecture**: Separation of concerns with clear boundaries
- **Single Responsibility**: Each module has one well-defined purpose
- **Type Safety**: Full type hints and Pydantic validation
- **No Magic**: Explicit, debuggable, and extensible code
- **Production Ready**: Error handling, logging, and health checks

## 🚀 Quick Start

### Prerequisites

1. **Python 3.11+**
2. **Ollama** with LLaMA 3 model installed

### Installation

1. **Clone the repository**
   ```bash
   cd "c:\Users\ASUS\Documents\AI Agent\6\Meal-planning-agent"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

5. **Install and start Ollama**
   ```bash
   # Download from https://ollama.ai
   # Then pull the LLaMA 3 model:
   ollama pull llama3
   ```

6. **Run the application**
   ```bash
   python -m app.api
   ```

The API will be available at `http://localhost:8000`

## 📚 API Usage

### Chat Endpoint

```bash
POST /chat
Content-Type: application/json

{
  "session_id": "user123",
  "message": "I want to lose weight"
}
```

**Response:**
```json
{
  "session_id": "user123",
  "message": "Great! I can help you create a weight loss meal plan. What's your daily calorie target?",
  "needs_more_info": true,
  "meal_plan": null
}
```

### Health Check

```bash
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "ollama": "connected",
  "rag_documents": 45,
  "active_sessions": 3
}
```

### Reset Session

```bash
POST /reset-session?session_id=user123
```

## 🎮 Example Conversation Flow

**User**: "I want to build muscle"

**Agent**: "Great! I can help you create a muscle gain meal plan. What's your daily calorie target? (e.g., 2500, 3000, 3500)"

**User**: "3000 calories per day"

**Agent**: "How many days should the meal plan cover? (e.g., 3 days, 1 week)"

**User**: "5 days"

**Agent**: "Do you have any dietary restrictions or allergies I should know about?"

**User**: "No, I'm good"

**Agent**: "Perfect! Let me create a meal plan for you based on:
- Goal: Muscle Gain
- Daily calories: 3000
- Duration: 5 days

Generating your personalized meal plan..."

*[Generates structured 5-day meal plan with explanations]*

## 🔧 Configuration

Edit [.env](.env) file:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3

# ChromaDB Configuration
CHROMA_PERSIST_DIRECTORY=./data/chroma

# Application Configuration
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO
```

## 🧪 Testing

Run the test suite:

```bash
pytest tests/ -v
```

## 📖 Key Components

### Conversation Manager
Orchestrates the conversation flow, determines what questions to ask, and when enough information is gathered.

### Goal Analyzer
Uses regex patterns to extract user goals, calorie targets, dietary restrictions, and preferences from natural language.

### Decision Engine
Decides what action to take (ask question, generate plan, clarify) based on conversation state.

### RAG Retriever
Performs semantic search over nutrition knowledge base to ground LLM responses in facts.

### Meal Planner
Generates structured meal plans using LLM with retrieved context, ensuring alignment with user goals.

## 🔐 Production Considerations

### Current Implementation (Development)
- In-memory session storage
- No authentication
- CORS allows all origins

### For Production
1. **Replace memory.py** with PostgreSQL/Redis for persistent storage
2. **Add authentication** (JWT, OAuth)
3. **Configure CORS** restrictively
4. **Add rate limiting**
5. **Implement logging** (structured logging to file/service)
6. **Add monitoring** (Prometheus, Grafana)
7. **Containerize** with Docker
8. **Add caching** for RAG queries

## 🛠️ Extending the System

### Adding Custom Knowledge

```python
from agent.rag.vector_store import VectorStore
from agent.rag.knowledge_base import add_custom_knowledge

vector_store = VectorStore()
custom_docs = [
    "Your custom nutrition knowledge here...",
    "More recipes and meal ideas..."
]
add_custom_knowledge(vector_store, custom_docs)
```

### Adding New Goals

Edit [agent/schemas.py](agent/schemas.py):

```python
class UserGoal(str, Enum):
    # ... existing goals
    DIABETES_MANAGEMENT = "diabetes_management"
```

Update [agent/goal_analyzer.py](agent/goal_analyzer.py) with keyword mappings.

## 📝 Code Standards

- **Type hints** on all function signatures
- **Docstrings** for all public functions (Google style)
- **No global variables** (except managed singletons)
- **No magic strings** (use enums and constants)
- **Predictable returns** (no None returns for APIs)
- **Error handling** at all I/O boundaries

## 🤝 Contributing

This is a production-grade reference implementation. For improvements:

1. Follow existing code patterns
2. Add type hints and docstrings
3. Write tests for new features
4. Update documentation

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built with FastAPI, ChromaDB, and Ollama
- Nutrition knowledge curated from USDA and sports nutrition research
- Clean architecture principles inspired by Uncle Bob Martin

---

**Built with ❤️ for healthy living and clean code**
