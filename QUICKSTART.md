# Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Step 1: Install Ollama & Pull Model (2 min)

**Windows:**
```powershell
# Download and install from https://ollama.ai
# Then run:
ollama pull llama3
```

Verify:
```powershell
ollama list
```

You should see `llama3` in the list.

---

### Step 2: Set Up Python Environment (1 min)

```powershell
cd "c:\Users\ASUS\Documents\AI Agent\6\Meal-planning-agent"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

### Step 3: Configure Environment (30 sec)

```powershell
copy .env.example .env
```

Default settings work out of the box! ✅

---

### Step 4: Start the Server (30 sec)

```powershell
python run.py
```

You should see:
```
🍽️  MEAL PLANNING AI AGENT
============================================================
Starting server on 0.0.0.0:8000
Using model: llama3
============================================================
```

---

### Step 5: Test It! (1 min)

**Option A: Use the example client**
```powershell
# In a new terminal (keep server running)
.\venv\Scripts\activate
python examples/client_example.py
```

**Option B: Use your browser**
Visit: http://localhost:8000/docs

Try the `/chat` endpoint with:
```json
{
  "session_id": "user123",
  "message": "I want to lose weight"
}
```

**Option C: Use cURL**
```powershell
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{\"session_id\": \"user123\", \"message\": \"I want to lose weight\"}'
```

---

## 🎯 Example Conversation

```
👤 User: "I want to build muscle"

🤖 Agent: "Great! I can help you create a muscle gain meal plan. 
          What's your daily calorie target? (e.g., 2500, 3000, 3500)"

👤 User: "3000 calories"

🤖 Agent: "How many days should the meal plan cover? (e.g., 3 days, 1 week)"

👤 User: "5 days"

🤖 Agent: "Do you have any dietary restrictions or allergies I should know about?"

👤 User: "I'm allergic to nuts"

🤖 Agent: "Perfect! Let me create a meal plan for you based on:
          - Goal: Muscle Gain
          - Daily calories: 3000
          - Duration: 5 days
          - Allergies: nuts
          
          Generating your personalized meal plan..."

[Generates complete 5-day meal plan with recipes and explanations]
```

---

## 📚 What You Get

### ✅ Production-Grade Architecture
- Clean separation of concerns
- Fully typed with Pydantic
- Modular and extensible
- No hardcoded values

### ✅ Advanced Features
- **RAG System**: Grounds responses in 45+ nutrition facts
- **Conversation Management**: Intelligent question flow
- **Goal Analysis**: Extracts intent from natural language
- **Multi-Day Planning**: 1-30 day meal plans
- **Dietary Support**: Vegetarian, vegan, keto, gluten-free, etc.
- **Allergy Awareness**: Respects food allergies

### ✅ Complete Documentation
- [README.md](README.md) - Overview and features
- [SETUP.md](SETUP.md) - Detailed setup guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- Inline code comments and docstrings

---

## 🎓 Learning Path

### Beginner
1. ✅ Run the example client
2. ✅ Try different goals (weight loss, muscle gain, health)
3. ✅ Test dietary restrictions
4. ✅ Explore the API docs at `/docs`

### Intermediate
1. 📖 Read the code in `agent/conversation_manager.py`
2. 🔧 Modify knowledge base in `agent/rag/knowledge_base.py`
3. 🧪 Run tests: `pytest tests/ -v`
4. 📝 Add a custom dietary restriction

### Advanced
1. 🏗️ Study the architecture in [ARCHITECTURE.md](ARCHITECTURE.md)
2. 🔌 Replace in-memory storage with PostgreSQL
3. 🛠️ Add a new agent tool
4. 🌐 Build a frontend UI
5. 🐳 Containerize with Docker

---

## 🆘 Troubleshooting

### "Ollama service not available"
```powershell
# Check if Ollama is running
ollama list

# Restart Ollama if needed
# (Restart the Ollama application)
```

### "Port 8000 already in use"
Edit `.env`:
```env
APP_PORT=8001
```

### Import errors
```powershell
# Make sure venv is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### ChromaDB errors
```powershell
# Delete and recreate database
Remove-Item -Recurse -Force data\
python run.py  # Will reinitialize
```

---

## 🔥 Key Files to Explore

| File | Purpose | Start Here |
|------|---------|-----------|
| `app/api.py` | FastAPI endpoints | ✅ Main entry point |
| `agent/conversation_manager.py` | Conversation orchestration | ✅ Core logic |
| `agent/goal_analyzer.py` | NLU for goals | 🧠 Pattern matching |
| `agent/rag/knowledge_base.py` | Nutrition facts | 📚 Knowledge |
| `agent/tools/meal_planner.py` | Meal generation | 🍽️ LLM prompts |

---

## 📊 Health Check

Visit: http://localhost:8000/health

```json
{
  "status": "healthy",
  "ollama": "connected",
  "rag_documents": 45,
  "active_sessions": 0
}
```

---

## 🎨 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check |
| `/health` | GET | Detailed status |
| `/chat` | POST | Main conversation |
| `/reset-session` | POST | Clear session |
| `/session/{id}` | GET | Session info |
| `/docs` | GET | Interactive API docs |

---

## 💡 Pro Tips

1. **Start simple**: Try basic conversations first
2. **Read responses**: The agent explains its reasoning
3. **Be specific**: More details = better plans
4. **Use examples**: See `examples/client_example.py`
5. **Check logs**: Server logs show what's happening
6. **Test variations**: Try different goals and restrictions
7. **Explore code**: Everything is documented

---

## 🌟 Next Steps

1. ✅ **Get comfortable**: Run several conversations
2. 📖 **Understand**: Read through the codebase
3. 🔧 **Customize**: Modify knowledge or add features
4. 🏗️ **Extend**: Build on top of this foundation
5. 🚀 **Deploy**: Prepare for production

---

## 📞 Getting Help

- **API Docs**: http://localhost:8000/docs
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Setup Issues**: See [SETUP.md](SETUP.md)
- **Code Questions**: Read docstrings and comments

---

**You're all set! Start chatting with your AI meal planning agent! 🎉**

```powershell
python run.py
```

Then visit http://localhost:8000/docs to explore!
