# Development Setup Guide

## Prerequisites

### 1. Install Python 3.11+

Download from [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python --version
```

### 2. Install Ollama

**Windows:**
- Download from [ollama.ai](https://ollama.ai)
- Install and start the Ollama service
- Verify: `ollama --version`

**Pull LLaMA 3 model:**
```bash
ollama pull llama3
```

## Setup Steps

### 1. Create Virtual Environment

```bash
cd "c:\Users\ASUS\Documents\AI Agent\6\Meal-planning-agent"
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.\venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
copy .env.example .env
```

Edit `.env` if you need custom configuration:
- `OLLAMA_BASE_URL`: Default is `http://localhost:11434`
- `OLLAMA_MODEL`: Default is `llama3`
- `APP_PORT`: Default is `8000`

### 5. Verify Ollama is Running

```bash
# Check if Ollama is accessible
curl http://localhost:11434/api/tags
```

## Running the Application

### Start the Server

```bash
python run.py
```

Or directly:
```bash
uvicorn app.api:app --reload
```

### Access the API

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Root**: http://localhost:8000/

## Testing the Agent

### Using the Example Client

```bash
python examples/client_example.py
```

### Using cURL

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"test123\", \"message\": \"I want to lose weight\"}"
```

### Using Python Requests

```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={
        "session_id": "test123",
        "message": "I want to lose weight"
    }
)

print(response.json())
```

## Development Workflow

### Code Formatting

```bash
black .
```

### Linting

```bash
ruff check .
```

### Running Tests

```bash
pytest tests/ -v
```

## Troubleshooting

### Ollama Not Connecting

1. Verify Ollama is running: `ollama list`
2. Check the base URL in `.env`
3. Try restarting Ollama service

### Import Errors

1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check Python version: `python --version` (should be 3.11+)

### ChromaDB Errors

1. Delete the data directory: `rm -rf data/`
2. Restart the application (will reinitialize)

### Port Already in Use

Change the port in `.env`:
```env
APP_PORT=8001
```

## Project Structure

```
Meal-planning-agent/
├── agent/                  # Core agent logic
│   ├── conversation_manager.py
│   ├── goal_analyzer.py
│   ├── decision_engine.py
│   ├── memory.py
│   ├── state.py
│   ├── schemas.py
│   ├── utils.py
│   ├── rag/               # RAG system
│   │   ├── retriever.py
│   │   ├── vector_store.py
│   │   └── knowledge_base.py
│   ├── llm/               # LLM integration
│   │   └── ollama_client.py
│   └── tools/             # Agent tools
│       ├── meal_planner.py
│       ├── ingredient_filter.py
│       └── explanation_generator.py
├── app/                   # FastAPI application
│   └── api.py
├── examples/              # Example scripts
│   └── client_example.py
├── config.py              # Configuration
├── requirements.txt       # Dependencies
├── run.py                # Main entry point
└── README.md             # Documentation
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Run Examples**: Try `python examples/client_example.py`
3. **Customize Knowledge**: Edit `agent/rag/knowledge_base.py`
4. **Add Features**: Extend the agent with new tools or goals

## Getting Help

- Check the [README.md](README.md) for architecture details
- Review code comments and docstrings
- Inspect the FastAPI interactive docs at `/docs`
