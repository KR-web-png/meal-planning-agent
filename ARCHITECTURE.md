# Architecture Documentation

## Overview

This meal planning agent follows clean architecture principles with clear separation of concerns and modular design.

## Layer Architecture

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │
│         app/api.py                  │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      Orchestration Layer            │
│  ┌─────────────────────────────┐   │
│  │  Conversation Manager       │   │
│  │  Decision Engine            │   │
│  └─────────────────────────────┘   │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│         Business Logic              │
│  ┌──────────┐  ┌─────────────┐     │
│  │   Tools  │  │  Analyzers  │     │
│  │  (Meal   │  │   (Goal)    │     │
│  │ Planner) │  │             │     │
│  └──────────┘  └─────────────┘     │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│      Infrastructure Layer           │
│  ┌──────────┐  ┌─────────────┐     │
│  │   LLM    │  │     RAG     │     │
│  │ (Ollama) │  │  (ChromaDB) │     │
│  └──────────┘  └─────────────┘     │
└─────────────────────────────────────┘
```

## Component Responsibilities

### API Layer (`app/api.py`)
- **Purpose**: HTTP interface for external clients
- **Responsibilities**:
  - Request validation (Pydantic)
  - Response formatting
  - Error handling
  - Session management delegation
- **Dependencies**: Orchestration layer only

### Orchestration Layer

#### Conversation Manager (`agent/conversation_manager.py`)
- **Purpose**: Orchestrate conversation flow
- **Responsibilities**:
  - Process user messages
  - Determine conversation phase
  - Decide what questions to ask
  - Coordinate with goal analyzer
- **Key Methods**:
  - `process_user_message()`: Main entry point
  - `_get_next_question()`: Question generation
  - `_handle_*_phase()`: Phase-specific logic

#### Decision Engine (`agent/decision_engine.py`)
- **Purpose**: Determine agent actions
- **Responsibilities**:
  - Decide when to ask vs. generate
  - Determine if RAG is needed
  - Validate state readiness
- **Key Methods**:
  - `decide_action()`: Main decision point
  - `should_use_rag()`: RAG necessity check
  - `get_rag_query()`: Query generation

### Business Logic Layer

#### Goal Analyzer (`agent/goal_analyzer.py`)
- **Purpose**: Extract information from natural language
- **Responsibilities**:
  - Goal identification
  - Calorie target extraction
  - Dietary restriction detection
  - Duration parsing
- **Pattern**: Regex-based NLU

#### Meal Planner (`agent/tools/meal_planner.py`)
- **Purpose**: Generate meal plans
- **Responsibilities**:
  - Build LLM prompts
  - Coordinate RAG retrieval
  - Validate generated plans
  - Provide fallback plans
- **Dependencies**: LLM client, RAG retriever

#### Ingredient Filter (`agent/tools/ingredient_filter.py`)
- **Purpose**: Validate ingredient compatibility
- **Responsibilities**:
  - Check allergies
  - Verify dietary restrictions
  - Suggest substitutions

#### Explanation Generator (`agent/tools/explanation_generator.py`)
- **Purpose**: Generate human-readable explanations
- **Responsibilities**:
  - Explain meal choices
  - Generate plan summaries
  - Provide contextual tips

### Infrastructure Layer

#### Ollama Client (`agent/llm/ollama_client.py`)
- **Purpose**: Interface with local LLM
- **Responsibilities**:
  - HTTP communication with Ollama
  - Request/response handling
  - Health checks
- **API Methods**:
  - `generate()`: Text completion
  - `chat()`: Conversation
  - `check_health()`: Service status

#### Vector Store (`agent/rag/vector_store.py`)
- **Purpose**: Manage document embeddings
- **Responsibilities**:
  - ChromaDB interface
  - Document storage
  - Similarity search
- **Technology**: ChromaDB with DuckDB backend

#### RAG Retriever (`agent/rag/retriever.py`)
- **Purpose**: Semantic document retrieval
- **Responsibilities**:
  - Query vector store
  - Format results
  - Score filtering
- **Returns**: `RetrievedDocument` objects

## Data Flow

### Chat Request Flow

```
User Request
    ↓
FastAPI Endpoint (/chat)
    ↓
Get/Create Session (Memory)
    ↓
Conversation Manager
    ├→ Goal Analyzer (extract info)
    └→ Update State
    ↓
Decision Engine
    ├→ Action: ASK_QUESTION
    │   └→ Return question
    │
    └→ Action: GENERATE_PLAN
        ↓
    RAG Retriever
        └→ Get relevant documents
        ↓
    Meal Planner
        └→ Build prompt with context
        ↓
    LLM (Ollama)
        └→ Generate structured plan
        ↓
    Validation & Formatting
        ↓
    Return to User
```

### State Management

```
ConversationState
    ├─ session_id: str
    ├─ phase: ConversationPhase
    ├─ preferences: UserPreferences
    │   ├─ goal: UserGoal
    │   ├─ dietary_restrictions: List[str]
    │   ├─ allergies: List[str]
    │   ├─ calorie_target: int
    │   └─ plan_duration_days: int
    └─ conversation_history: List[dict]
```

## Design Patterns

### Strategy Pattern
- **Where**: Decision Engine
- **Why**: Different actions based on conversation phase
- **Benefit**: Easy to add new actions

### Repository Pattern
- **Where**: Memory, Vector Store
- **Why**: Abstract storage details
- **Benefit**: Easy to swap implementations

### Factory Pattern
- **Where**: State initialization
- **Why**: Complex object creation
- **Benefit**: Centralized state creation

### Dependency Injection
- **Where**: Tool initialization
- **Why**: Testability and flexibility
- **Benefit**: Mock dependencies in tests

## Extension Points

### Adding a New Goal

1. Update `agent/schemas.py`:
   ```python
   class UserGoal(str, Enum):
       NEW_GOAL = "new_goal"
   ```

2. Update `agent/goal_analyzer.py`:
   ```python
   GOAL_KEYWORDS = {
       UserGoal.NEW_GOAL: ["keyword1", "keyword2"]
   }
   ```

3. Update `agent/tools/explanation_generator.py`:
   ```python
   goal_strategies = {
       "new_goal": {
           "focus": "...",
           "benefits": "..."
       }
   }
   ```

### Adding a New Tool

1. Create `agent/tools/new_tool.py`:
   ```python
   class NewTool:
       def __init__(self, dependency):
           self.dependency = dependency
       
       def execute(self, params):
           # Tool logic
           pass
   ```

2. Register in `app/api.py`:
   ```python
   new_tool = NewTool(dependency)
   ```

3. Use in meal planning flow

### Replacing Memory with Database

1. Implement new class matching `ConversationMemory` interface
2. Replace import in `app/api.py`
3. Update initialization in lifespan

Example:
```python
class PostgresMemory:
    async def get_or_create_session(self, session_id):
        # Database query
        pass
```

## Testing Strategy

### Unit Tests
- Test each module in isolation
- Mock dependencies
- Focus on business logic

### Integration Tests
- Test component interactions
- Use real dependencies
- Verify data flow

### End-to-End Tests
- Test full conversation flows
- Use test client
- Validate complete scenarios

## Performance Considerations

### Bottlenecks
1. **LLM Generation**: 2-10 seconds per request
2. **RAG Retrieval**: <100ms
3. **State Management**: <10ms (in-memory)

### Optimizations
1. **Cache RAG queries**: Same query → same results
2. **Batch processing**: Multiple conversations
3. **Async everywhere**: Non-blocking I/O
4. **Connection pooling**: Reuse HTTP connections

### Scaling Strategy
1. **Horizontal**: Multiple FastAPI instances
2. **Load balancer**: Distribute requests
3. **Shared state**: Redis/PostgreSQL
4. **Cache layer**: Redis for RAG queries

## Security Considerations

### Current State (Development)
- No authentication
- Open CORS
- In-memory sessions

### Production Requirements
1. **Authentication**: JWT tokens
2. **Authorization**: User-based access
3. **Rate limiting**: Prevent abuse
4. **Input validation**: Pydantic + sanitization
5. **CORS**: Restricted origins
6. **HTTPS**: TLS encryption
7. **Secrets management**: Vault/KMS

## Monitoring & Observability

### Metrics to Track
- Request count
- Response times
- Error rates
- Active sessions
- RAG query performance
- LLM generation time

### Logging Strategy
- Structured JSON logging
- Request/response logging
- Error tracking with stack traces
- Session lifecycle events

### Health Checks
- `/health` endpoint
- Ollama connectivity
- RAG system readiness
- Memory usage

---

**This architecture prioritizes:**
- ✅ Modularity
- ✅ Testability
- ✅ Extensibility
- ✅ Maintainability
- ✅ Type Safety
- ✅ Clean Code
