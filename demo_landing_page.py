"""Quick demo of the meal landing page - opens in browser."""

import webbrowser
from agent.meal_order_storage import meal_order_storage

# Create a delicious test meal
demo_meal = {
    'name': 'Mediterranean Grilled Salmon Bowl',
    'description': 'Wild-caught salmon grilled to perfection, served over quinoa with roasted vegetables, feta cheese, and lemon-herb dressing',
    'calories': 620,
    'protein_g': 45,
    'carbs_g': 48,
    'fat_g': 24,
    'why_it_fits': 'Perfect balance of omega-3 fatty acids and lean protein to support muscle gain while providing sustained energy from complex carbs',
    'location': 'Los Angeles, CA'
}

# Store and get URL
meal_id = meal_order_storage.store_meal(demo_meal)
url = f"http://localhost:8000/order/{meal_id}"

print("=" * 60)
print("🍽️  MEAL LANDING PAGE DEMO")
print("=" * 60)
print(f"\n✅ Created demo meal: {demo_meal['name']}")
print(f"📍 Meal ID: {meal_id}")
print(f"🔗 URL: {url}")
print(f"\n🌐 Opening in your browser...")
print("\n💡 Make sure the server is running: python run.py")
print("=" * 60)

# Open in default browser
webbrowser.open(url)
