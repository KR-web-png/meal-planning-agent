# 📚 Project Index

## Quick Navigation

### 🚀 Getting Started
- **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes
- **[SETUP.md](SETUP.md)** - Detailed installation guide
- **[verify_setup.py](verify_setup.py)** - Verify your setup

### 📖 Documentation
- **[README.md](README.md)** - Project overview and features
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design and patterns
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project summary

### 🏃 Running the Application
- **[run.py](run.py)** - Main entry point to start server
- **[config.py](config.py)** - Configuration management
- **[.env.example](.env.example)** - Environment template

### 💻 Example Code
- **[examples/client_example.py](examples/client_example.py)** - Demo client

### 🧪 Testing
- **[tests/test_agent.py](tests/test_agent.py)** - Unit tests
- **[verify_setup.py](verify_setup.py)** - Setup verification

---

## 📂 Code Organization

### Core Agent Logic (`agent/`)

#### Orchestration
- **[conversation_manager.py](agent/conversation_manager.py)** - Conversation flow orchestration
- **[decision_engine.py](agent/decision_engine.py)** - Agent action decisions

#### Analysis & State
- **[goal_analyzer.py](agent/goal_analyzer.py)** - Natural language understanding
- **[state.py](agent/state.py)** - Conversation state management
- **[memory.py](agent/memory.py)** - Session storage
- **[schemas.py](agent/schemas.py)** - Pydantic data models

#### RAG System (`agent/rag/`)
- **[retriever.py](agent/rag/retriever.py)** - Document retrieval
- **[vector_store.py](agent/rag/vector_store.py)** - ChromaDB interface
- **[knowledge_base.py](agent/rag/knowledge_base.py)** - Nutrition knowledge

#### LLM Integration (`agent/llm/`)
- **[ollama_client.py](agent/llm/ollama_client.py)** - Ollama API client

#### Agent Tools (`agent/tools/`)
- **[meal_planner.py](agent/tools/meal_planner.py)** - Meal plan generation
- **[ingredient_filter.py](agent/tools/ingredient_filter.py)** - Dietary validation
- **[explanation_generator.py](agent/tools/explanation_generator.py)** - Explanations

#### Utilities
- **[utils.py](agent/utils.py)** - Helper functions

### API Layer (`app/`)
- **[api.py](app/api.py)** - FastAPI REST endpoints

---

## 🎯 Common Tasks

### First Time Setup
```powershell
# 1. Verify setup
python verify_setup.py

# 2. If issues, install dependencies
pip install -r requirements.txt

# 3. Copy environment file
copy .env.example .env

# 4. Install Ollama and pull model
ollama pull llama3

# 5. Run verification again
python verify_setup.py
```

### Running the Server
```powershell
python run.py
```

### Testing the System
```powershell
# Option 1: Use example client
python examples/client_example.py

# Option 2: Use API docs
# Visit http://localhost:8000/docs

# Option 3: Run tests
pytest tests/ -v
```

### Making Changes

#### Add New Goal
1. Edit [agent/schemas.py](agent/schemas.py) - Add to `UserGoal` enum
2. Edit [agent/goal_analyzer.py](agent/goal_analyzer.py) - Add keywords
3. Edit [agent/tools/explanation_generator.py](agent/tools/explanation_generator.py) - Add strategy

#### Add New Tool
1. Create `agent/tools/your_tool.py`
2. Implement tool class
3. Integrate in [agent/tools/meal_planner.py](agent/tools/meal_planner.py)

#### Modify Knowledge
1. Edit [agent/rag/knowledge_base.py](agent/rag/knowledge_base.py)
2. Add documents to `NUTRITION_KNOWLEDGE`
3. Restart server (auto-reloads knowledge)

---

## 📋 File Reference

### Configuration Files
| File | Purpose |
|------|---------|
| [config.py](config.py) | Settings management |
| [.env.example](.env.example) | Environment template |
| [requirements.txt](requirements.txt) | Python dependencies |
| [.gitignore](.gitignore) | Git ignore rules |

### Documentation Files
| File | Purpose |
|------|---------|
| [README.md](README.md) | Main documentation |
| [QUICKSTART.md](QUICKSTART.md) | Quick start guide |
| [SETUP.md](SETUP.md) | Setup instructions |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture details |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Project summary |
| [INDEX.md](INDEX.md) | This file |

### Python Modules (30+)
| Module | Lines | Purpose |
|--------|-------|---------|
| [app/api.py](app/api.py) | ~200 | FastAPI endpoints |
| [agent/conversation_manager.py](agent/conversation_manager.py) | ~200 | Conversation logic |
| [agent/goal_analyzer.py](agent/goal_analyzer.py) | ~150 | NLU extraction |
| [agent/decision_engine.py](agent/decision_engine.py) | ~100 | Action decisions |
| [agent/state.py](agent/state.py) | ~100 | State management |
| [agent/memory.py](agent/memory.py) | ~100 | Session storage |
| [agent/schemas.py](agent/schemas.py) | ~100 | Data models |
| [agent/utils.py](agent/utils.py) | ~150 | Utilities |
| [agent/rag/retriever.py](agent/rag/retriever.py) | ~100 | Document retrieval |
| [agent/rag/vector_store.py](agent/rag/vector_store.py) | ~150 | Vector storage |
| [agent/rag/knowledge_base.py](agent/rag/knowledge_base.py) | ~200 | Knowledge base |
| [agent/llm/ollama_client.py](agent/llm/ollama_client.py) | ~150 | LLM client |
| [agent/tools/meal_planner.py](agent/tools/meal_planner.py) | ~150 | Meal planning |
| [agent/tools/ingredient_filter.py](agent/tools/ingredient_filter.py) | ~100 | Filtering |
| [agent/tools/explanation_generator.py](agent/tools/explanation_generator.py) | ~150 | Explanations |

**Total: ~2000+ lines of production code**

---

## 🔍 Finding What You Need

### "I want to understand the conversation flow"
→ Read [agent/conversation_manager.py](agent/conversation_manager.py)

### "I want to see how goals are extracted"
→ Read [agent/goal_analyzer.py](agent/goal_analyzer.py)

### "I want to understand RAG"
→ Read [agent/rag/retriever.py](agent/rag/retriever.py) and [agent/rag/knowledge_base.py](agent/rag/knowledge_base.py)

### "I want to see the LLM integration"
→ Read [agent/llm/ollama_client.py](agent/llm/ollama_client.py)

### "I want to understand the API"
→ Read [app/api.py](app/api.py)

### "I want to see how meal plans are generated"
→ Read [agent/tools/meal_planner.py](agent/tools/meal_planner.py)

### "I want to understand the architecture"
→ Read [ARCHITECTURE.md](ARCHITECTURE.md)

### "I want to run it now"
→ Read [QUICKSTART.md](QUICKSTART.md)

---

## 🎓 Learning Path

### Level 1: User
1. ✅ [QUICKSTART.md](QUICKSTART.md) - Get it running
2. ✅ [examples/client_example.py](examples/client_example.py) - Try examples
3. ✅ API Docs at http://localhost:8000/docs

### Level 2: Developer
1. 📖 [ARCHITECTURE.md](ARCHITECTURE.md) - Understand design
2. 📖 [agent/conversation_manager.py](agent/conversation_manager.py) - Core logic
3. 📖 [agent/rag/knowledge_base.py](agent/rag/knowledge_base.py) - Knowledge
4. 🧪 [tests/test_agent.py](tests/test_agent.py) - Testing

### Level 3: Architect
1. 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md) - Full architecture
2. 🏗️ Review all `agent/` modules
3. 🏗️ Study the layered design
4. 🏗️ Plan extensions

---

## 📞 Support

### Setup Issues
→ Run [verify_setup.py](verify_setup.py)
→ Check [SETUP.md](SETUP.md)

### Understanding Code
→ Read docstrings in modules
→ Check [ARCHITECTURE.md](ARCHITECTURE.md)

### API Questions
→ Visit http://localhost:8000/docs
→ Read [app/api.py](app/api.py)

### Feature Requests
→ Study existing tools in `agent/tools/`
→ Follow extension patterns

---

## ✅ Checklist

### Before First Run
- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ollama installed and running
- [ ] llama3 model pulled (`ollama pull llama3`)
- [ ] .env file created (`copy .env.example .env`)
- [ ] Verification passed (`python verify_setup.py`)

### Running Successfully
- [ ] Server starts without errors
- [ ] Health check returns healthy (`http://localhost:8000/health`)
- [ ] Can access API docs (`http://localhost:8000/docs`)
- [ ] Example client works (`python examples/client_example.py`)

### Understanding the System
- [ ] Read README.md
- [ ] Understand conversation flow
- [ ] Understand RAG system
- [ ] Know how to add features

---

## 🌟 Key Files to Study

For understanding the complete system, focus on these files in order:

1. **[schemas.py](agent/schemas.py)** - Understand data structures
2. **[conversation_manager.py](agent/conversation_manager.py)** - Core flow
3. **[goal_analyzer.py](agent/goal_analyzer.py)** - NLU patterns
4. **[decision_engine.py](agent/decision_engine.py)** - Decision logic
5. **[rag/retriever.py](agent/rag/retriever.py)** - RAG system
6. **[tools/meal_planner.py](agent/tools/meal_planner.py)** - Generation
7. **[api.py](app/api.py)** - API layer

---

**Total Project Size:**
- 📁 **30+ files**
- 💻 **2000+ lines of code**
- 📚 **4 documentation files**
- ✅ **Production-ready**

**Start here:** [QUICKSTART.md](QUICKSTART.md)
