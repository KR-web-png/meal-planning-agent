"""System verification script.

Run this to verify your setup is complete and working.
"""

import sys
import asyncio
from pathlib import Path


def check_python_version():
    """Check Python version is 3.11+."""
    print("🔍 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 11:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} (need 3.11+)")
        return False


def check_dependencies():
    """Check if required packages are installed."""
    print("\n🔍 Checking dependencies...")
    
    required = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "httpx",
        "chromadb",
        "sentence_transformers"
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


async def check_ollama():
    """Check if Ollama is running and has llama3."""
    print("\n🔍 Checking Ollama...")
    
    try:
        import httpx
        
        async with httpx.AsyncClient(timeout=5) as client:
            # Check if Ollama is running
            try:
                response = await client.get("http://localhost:11434/api/tags")
                if response.status_code == 200:
                    print("✅ Ollama service is running")
                    
                    # Check for llama3 model
                    data = response.json()
                    models = [m.get("name", "") for m in data.get("models", [])]
                    
                    if any("llama3" in m for m in models):
                        print("✅ llama3 model is available")
                        return True
                    else:
                        print("❌ llama3 model not found")
                        print("   Run: ollama pull llama3")
                        return False
                else:
                    print("❌ Ollama service not responding correctly")
                    return False
                    
            except httpx.ConnectError:
                print("❌ Cannot connect to Ollama")
                print("   Make sure Ollama is running")
                return False
                
    except ImportError:
        print("❌ httpx not installed")
        return False


def check_project_structure():
    """Verify project structure is complete."""
    print("\n🔍 Checking project structure...")
    
    required_paths = [
        "agent/conversation_manager.py",
        "agent/goal_analyzer.py",
        "agent/decision_engine.py",
        "agent/memory.py",
        "agent/state.py",
        "agent/schemas.py",
        "agent/utils.py",
        "agent/rag/retriever.py",
        "agent/rag/vector_store.py",
        "agent/rag/knowledge_base.py",
        "agent/llm/ollama_client.py",
        "agent/tools/meal_planner.py",
        "agent/tools/ingredient_filter.py",
        "agent/tools/explanation_generator.py",
        "app/api.py",
        "config.py",
        "requirements.txt",
        "run.py"
    ]
    
    base_path = Path(__file__).parent
    all_exist = True
    
    for path_str in required_paths:
        path = base_path / path_str
        if path.exists():
            print(f"✅ {path_str}")
        else:
            print(f"❌ {path_str}")
            all_exist = False
    
    return all_exist


def check_env_file():
    """Check if .env file exists."""
    print("\n🔍 Checking environment configuration...")
    
    env_path = Path(__file__).parent / ".env"
    env_example = Path(__file__).parent / ".env.example"
    
    if env_path.exists():
        print("✅ .env file exists")
        return True
    elif env_example.exists():
        print("⚠️  .env file not found")
        print("   Run: copy .env.example .env")
        return False
    else:
        print("❌ .env.example not found")
        return False


async def test_imports():
    """Test importing core modules."""
    print("\n🔍 Testing module imports...")
    
    try:
        from agent.conversation_manager import ConversationManager
        print("✅ ConversationManager")
        
        from agent.goal_analyzer import GoalAnalyzer
        print("✅ GoalAnalyzer")
        
        from agent.decision_engine import DecisionEngine
        print("✅ DecisionEngine")
        
        from agent.llm.ollama_client import OllamaClient
        print("✅ OllamaClient")
        
        from agent.rag.vector_store import VectorStore
        print("✅ VectorStore")
        
        from agent.rag.retriever import RAGRetriever
        print("✅ RAGRetriever")
        
        from agent.tools.meal_planner import MealPlanner
        print("✅ MealPlanner")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False


async def main():
    """Run all verification checks."""
    print("=" * 60)
    print("🍽️  MEAL PLANNING AGENT - SYSTEM VERIFICATION")
    print("=" * 60)
    
    results = []
    
    # Run checks
    results.append(("Python Version", check_python_version()))
    results.append(("Dependencies", check_dependencies()))
    results.append(("Project Structure", check_project_structure()))
    results.append(("Environment File", check_env_file()))
    results.append(("Module Imports", await test_imports()))
    results.append(("Ollama Service", await check_ollama()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    for check_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("=" * 60)
        print("\n✅ Your system is ready!")
        print("\nNext steps:")
        print("1. Run the server: python run.py")
        print("2. Visit: http://localhost:8000/docs")
        print("3. Try: python examples/client_example.py")
        print("\nHappy meal planning! 🍽️")
    else:
        print("⚠️  SOME CHECKS FAILED")
        print("=" * 60)
        print("\n❌ Please fix the issues above before running the agent.")
        print("\nCommon fixes:")
        print("- Install dependencies: pip install -r requirements.txt")
        print("- Copy env file: copy .env.example .env")
        print("- Install Ollama: https://ollama.ai")
        print("- Pull model: ollama pull llama3")
    
    print("\n" + "=" * 60)
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
