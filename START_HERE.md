# ⚡ INSTANT START GUIDE

**Time to running: ~5 minutes**

---

## Prerequisites Checklist

Before starting, make sure you have:
- ☑️ Python 3.11 or higher
- ☑️ Git (optional, for version control)
- ☑️ Terminal/PowerShell access

---

## 🚀 4 Steps to Get Running

### Step 1: Install Ollama (2 minutes)

**Windows:**
1. Download from https://ollama.ai
2. Run the installer
3. Open PowerShell and run:
   ```powershell
   ollama pull llama3
   ```

**Verify:**
```powershell
ollama list
# Should show llama3 in the list
```

---

### Step 2: Setup Python Environment (1 minute)

```powershell
# Navigate to project
cd "c:\Users\ASUS\Documents\AI Agent\6\Meal-planning-agent"

# Create virtual environment
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 3: Configure (30 seconds)

```powershell
# Copy environment template
copy .env.example .env

# That's it! Default settings work out of the box
```

---

### Step 4: Verify & Run (1 minute)

```powershell
# Verify setup
python verify_setup.py

# If all checks pass, start the server
python run.py
```

**You should see:**
```
============================================================
🍽️  MEAL PLANNING AI AGENT
============================================================
Starting server on 0.0.0.0:8000
Using model: llama3
============================================================
✅ All systems initialized
```

---

## ✅ Success! Now What?

### Option 1: Try the Interactive API Docs
Open your browser: **http://localhost:8000/docs**

1. Click on `/chat` endpoint
2. Click "Try it out"
3. Enter:
   ```json
   {
     "session_id": "test123",
     "message": "I want to lose weight"
   }
   ```
4. Click "Execute"
5. See the agent respond!

---

### Option 2: Run the Example Client

In a **new terminal** (keep server running):

```powershell
cd "c:\Users\ASUS\Documents\AI Agent\6\Meal-planning-agent"
.\venv\Scripts\activate
python examples/client_example.py
```

Watch a complete conversation unfold automatically!

---

### Option 3: Use cURL

```powershell
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{\"session_id\": \"user123\", \"message\": \"I want to build muscle\"}'
```

---

## 🎯 Example Conversations

### Weight Loss
```
You: "I want to lose weight"
Agent: "What's your daily calorie target?"
You: "1800 calories"
Agent: "How many days should the plan cover?"
You: "3 days"
Agent: "Any dietary restrictions?"
You: "I'm vegetarian"
Agent: [Generates 3-day vegetarian weight loss plan]
```

### Muscle Gain
```
You: "Help me build muscle with 3000 calories for 5 days"
Agent: [Immediately generates plan with all info provided]
```

### Sports Performance
```
You: "I'm training for a marathon"
Agent: [Asks follow-up questions, generates athletic meal plan]
```

---

## 📊 Health Check

Visit: **http://localhost:8000/health**

You should see:
```json
{
  "status": "healthy",
  "ollama": "connected",
  "rag_documents": 45,
  "active_sessions": 0
}
```

---

## 🆘 Troubleshooting

### "Ollama service not available"
```powershell
# Check Ollama is running
ollama list

# If not listed, pull the model
ollama pull llama3
```

### "Port 8000 already in use"
Edit `.env` file:
```
APP_PORT=8001
```

### Module not found errors
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### ChromaDB errors
```powershell
# Delete the data directory
Remove-Item -Recurse -Force data

# Restart server (will recreate)
python run.py
```

---

## 📚 Next Steps

### Learn More
- 📖 Read [README.md](README.md) for full documentation
- 🏗️ Read [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- 📂 See [INDEX.md](INDEX.md) for navigation

### Customize
- ✏️ Edit [agent/rag/knowledge_base.py](agent/rag/knowledge_base.py) to add nutrition facts
- 🎯 Add new goals in [agent/schemas.py](agent/schemas.py)
- 🛠️ Create custom tools in [agent/tools/](agent/tools/)

### Extend
- 🔌 Replace in-memory storage with database
- 🎨 Build a frontend UI
- 🐳 Containerize with Docker
- 🔐 Add authentication

---

## 🎓 Learning Resources

### Understanding the Code
1. Start with [agent/schemas.py](agent/schemas.py) - data models
2. Then [agent/conversation_manager.py](agent/conversation_manager.py) - core logic
3. Then [agent/tools/meal_planner.py](agent/tools/meal_planner.py) - generation

### Testing Your Changes
```powershell
# Run tests
pytest tests/ -v

# Format code
black .

# Lint code
ruff check .
```

---

## 💡 Pro Tips

1. **Start simple** - Try basic conversations first
2. **Use the API docs** - Interactive and easy at `/docs`
3. **Check logs** - Server shows what's happening
4. **Read docstrings** - Every function is documented
5. **Try examples** - Learn from working code

---

## 🎉 You're Ready!

The agent is now running and ready to create personalized meal plans!

**Quick Commands:**
```powershell
# Start server
python run.py

# Run example
python examples/client_example.py

# Verify setup
python verify_setup.py

# Run tests
pytest tests/ -v
```

**URLs:**
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Root: http://localhost:8000

---

## 🌟 Features You Can Use Right Now

✅ **5 User Goals**: Weight loss, muscle gain, health, sports, lifestyle
✅ **Dietary Support**: Vegetarian, vegan, keto, gluten-free, and more
✅ **Multi-Day Plans**: 1-30 days of personalized meals
✅ **Smart Questions**: Agent asks only what it needs
✅ **RAG-Powered**: Grounded in 45+ nutrition facts
✅ **Explanations**: Understand why each meal was chosen
✅ **Calorie Tracking**: Target your specific needs
✅ **Allergy Aware**: Respects food allergies

---

## 🚦 Status Indicators

When running `python verify_setup.py`, you should see:

```
✅ PASS - Python Version
✅ PASS - Dependencies
✅ PASS - Project Structure
✅ PASS - Environment File
✅ PASS - Module Imports
✅ PASS - Ollama Service

🎉 ALL CHECKS PASSED!
```

---

**Happy meal planning! 🍽️**

Questions? Check [INDEX.md](INDEX.md) for complete navigation.
