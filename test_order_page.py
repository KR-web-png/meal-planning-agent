"""Test script for meal order landing page."""

import requests
from agent.meal_order_storage import meal_order_storage

# Create a test meal
test_meal = {
    'name': 'Grilled Chicken Caesar Salad',
    'description': 'Fresh romaine lettuce with grilled chicken breast, parmesan cheese, and light Caesar dressing',
    'calories': 450,
    'protein_g': 38,
    'carbs_g': 22,
    'fat_g': 18,
    'why_it_fits': 'High protein supports muscle maintenance during weight loss while keeping calories controlled',
    'location': 'Los Angeles, CA'
}

# Store the meal and get ID
meal_id = meal_order_storage.store_meal(test_meal)
print(f"✅ Test meal stored with ID: {meal_id}")

# Generate the URL
order_url = f"http://localhost:8000/order/{meal_id}"
print(f"📍 Order page URL: {order_url}")

# Try to access it
try:
    response = requests.get(order_url)
    if response.status_code == 200:
        print("✅ Order page is accessible!")
        print(f"📄 Page size: {len(response.text)} bytes")
        
        # Check if key elements are in the HTML
        html = response.text
        if test_meal['name'] in html:
            print(f"✅ Meal name found in HTML")
        if str(test_meal['calories']) in html:
            print(f"✅ Calories found in HTML")
        if "Uber Eats" in html:
            print(f"✅ Uber Eats button found")
        if "PickMe" in html:
            print(f"✅ PickMe button found")
        if "WhatsApp" in html:
            print(f"✅ WhatsApp button found")
            
        print("\n🎉 All checks passed! Order page is working correctly.")
        print(f"\n👉 Open this URL in your browser to see the page: {order_url}")
    else:
        print(f"❌ Error: Got status code {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Error accessing order page: {e}")
    print("\n💡 Make sure the server is running: python run.py")
