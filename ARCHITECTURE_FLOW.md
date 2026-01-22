# Complete Uber Eats Integration Flow

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERACTION                            │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 1: User Request                                               │
│  "I want to order restaurant food"                                  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 2: Agent Confirmation                                         │
│  State: AWAITING_UBER_EATS_CONFIRMATION                            │
│  "Would you like me to help you order from Uber Eats?"             │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 3: Location Collection                                        │
│  State: AWAITING_USER_LOCATION                                     │
│  "What's your delivery location? (city, state or zip code)"        │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 4: AI Meal Generation                                         │
│  State: SUGGESTING_RESTAURANT_MEAL                                 │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ UberEatsService.suggest_restaurant_meal()                    │ │
│  │                                                              │ │
│  │  ┌─────────────────────────────────────────────────────┐    │ │
│  │  │ 1. Build AI Prompt with:                            │    │ │
│  │  │    - User's goal (weight loss, muscle gain, etc.)   │    │ │
│  │  │    - Calorie target                                 │    │ │
│  │  │    - Dietary restrictions                           │    │ │
│  │  │    - Allergies                                      │    │ │
│  │  │    - Preferences                                    │    │ │
│  │  └─────────────────────────────────────────────────────┘    │ │
│  │                         │                                    │ │
│  │                         ▼                                    │ │
│  │  ┌─────────────────────────────────────────────────────┐    │ │
│  │  │ 2. LLM Generates Meal Suggestion:                   │    │ │
│  │  │    - Name: "Grilled Chicken Caesar Salad"           │    │ │
│  │  │    - Description: "Fresh romaine..."               │    │ │
│  │  │    - Calories: 450                                  │    │ │
│  │  │    - Protein: 38g                                   │    │ │
│  │  │    - Carbs: 22g                                     │    │ │
│  │  │    - Fats: 18g                                      │    │ │
│  │  │    - Why it fits: "High protein supports..."       │    │ │
│  │  └─────────────────────────────────────────────────────┘    │ │
│  │                         │                                    │ │
│  │                         ▼                                    │ │
│  │  ┌─────────────────────────────────────────────────────┐    │ │
│  │  │ 3. meal_order_storage.store_meal()                  │    │ │
│  │  │    Returns UUID: "a1b2c3d4-..."                     │    │ │
│  │  └─────────────────────────────────────────────────────┘    │ │
│  │                         │                                    │ │
│  │                         ▼                                    │ │
│  │  ┌─────────────────────────────────────────────────────┐    │ │
│  │  │ 4. Generate Custom URL:                             │    │ │
│  │  │    http://localhost:8000/order/{meal_id}           │    │ │
│  │  └─────────────────────────────────────────────────────┘    │ │
│  └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 5: Show Meal Suggestion to User                              │
│                                                                     │
│  🍽️ Restaurant Meal Suggestion                                     │
│  Grilled Chicken Caesar Salad                                      │
│  Calories: 450 | Protein: 38g | Carbs: 22g | Fats: 18g           │
│                                                                     │
│  🛵 Ready to Order?                                                 │
│  👉 http://localhost:8000/order/a1b2c3d4-...                       │
│                                                                     │
│  You'll be able to order from:                                     │
│  • Uber Eats                                                       │
│  • PickMe Food                                                     │
│  • WhatsApp                                                        │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 6: User Clicks Custom Link                                   │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 7: API Endpoint Handles Request                              │
│                                                                     │
│  GET /order/{meal_id}                                              │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 1. meal_order_storage.get_meal(meal_id)                      │ │
│  │    - Checks if meal exists                                   │ │
│  │    - Verifies not expired (< 24 hours old)                   │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                         │                                          │
│                         ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 2. generate_meal_order_html(meal_data)                       │ │
│  │    - Generates beautiful HTML page                           │ │
│  │    - Includes all meal details                               │ │
│  │    - Creates platform buttons                                │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                         │                                          │
│                         ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 3. Return HTMLResponse                                       │ │
│  └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 8: Beautiful Landing Page Displays                           │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │ ╔═══════════════════════════════════════════════════════╗  │  │
│  │ ║        🍽️ Your Personalized Meal                     ║  │  │
│  │ ║   (Purple gradient header)                            ║  │  │
│  │ ╠═══════════════════════════════════════════════════════╣  │  │
│  │ ║                                                       ║  │  │
│  │ ║  Grilled Chicken Caesar Salad                        ║  │  │
│  │ ║  Fresh romaine lettuce with grilled chicken...       ║  │  │
│  │ ║                                                       ║  │  │
│  │ ║  ┌─────┬─────┬─────┬─────┐                           ║  │  │
│  │ ║  │ 450 │ 38g │ 22g │ 18g │                           ║  │  │
│  │ ║  │ Cal │ Pro │ Crb │ Fat │                           ║  │  │
│  │ ║  └─────┴─────┴─────┴─────┘                           ║  │  │
│  │ ║                                                       ║  │  │
│  │ ║  ✅ Why This Meal?                                    ║  │  │
│  │ ║  High protein supports muscle maintenance...         ║  │  │
│  │ ║                                                       ║  │  │
│  │ ║  🛵 Order This Meal Now                              ║  │  │
│  │ ║                                                       ║  │  │
│  │ ║  ┌─────────────────────────────────────────┐         ║  │  │
│  │ ║  │ 🚗 Order on Uber Eats       │ (Black)   │         ║  │  │
│  │ ║  ├─────────────────────────────────────────┤         ║  │  │
│  │ ║  │ 🛺 Order on PickMe Food    │ (Orange)  │         ║  │  │
│  │ ║  ├─────────────────────────────────────────┤         ║  │  │
│  │ ║  │ 💬 Order via WhatsApp      │ (Green)   │         ║  │  │
│  │ ║  └─────────────────────────────────────────┘         ║  │  │
│  │ ║                                                       ║  │  │
│  │ ║  📍 Delivery to: Los Angeles, CA                     ║  │  │
│  │ ╚═══════════════════════════════════════════════════════╝  │  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 9: User Clicks Platform Button                               │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │ Uber Eats        │  │ PickMe Food      │  │ WhatsApp         │ │
│  │ ↓                │  │ ↓                │  │ ↓                │ │
│  │ ubereats.com/    │  │ pickme.lk/food   │  │ wa.me/?text=...  │ │
│  │ search?q=Grilled │  │ ?search=Grilled  │  │                  │ │
│  │ +Chicken+Caesar  │  │ +Chicken+Caesar  │  │                  │ │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  Step 10: Platform Page Opens with Meal Pre-Searched               │
│  User completes order on their chosen platform                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
meal_data = {
    'name': 'Grilled Chicken Caesar Salad',
    'description': 'Fresh romaine lettuce...',
    'calories': 450,
    'protein_g': 38,
    'carbs_g': 22,
    'fat_g': 18,
    'why_it_fits': 'High protein supports...',
    'location': 'Los Angeles, CA'
}
     │
     ▼
meal_id = store_meal(meal_data)
# Returns: "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
     │
     ▼
order_url = f"{settings.app_url}/order/{meal_id}"
# Returns: "http://localhost:8000/order/a1b2c3d4-..."
     │
     ▼
[User clicks link]
     │
     ▼
meal_data = get_meal(meal_id)
     │
     ▼
html = generate_meal_order_html(meal_data)
     │
     ▼
[Beautiful page displays]
```

## Key Components

### 1. Storage Layer
- **File**: `agent/meal_order_storage.py`
- **Class**: `MealOrderStorage`
- **Storage**: In-memory dictionary
- **Expiry**: 24 hours
- **ID Generation**: UUID4 (cryptographically secure)

### 2. Service Layer
- **File**: `agent/tools/uber_eats_service.py`
- **Class**: `UberEatsService`
- **Methods**:
  - `suggest_restaurant_meal()` - AI generation + storage
  - `format_meal_suggestion_message()` - Chat message formatting

### 3. API Layer
- **File**: `app/api.py`
- **Endpoint**: `GET /order/{meal_id}`
- **Function**: `generate_meal_order_html()`
- **Response**: HTMLResponse with full page

### 4. Conversation Layer
- **File**: `agent/state.py`
- **States**:
  - `AWAITING_UBER_EATS_CONFIRMATION`
  - `AWAITING_USER_LOCATION`
  - `SUGGESTING_RESTAURANT_MEAL`
  - `AWAITING_MEAL_FEEDBACK`

## Security Measures

```
┌─────────────────────────────────────────────────┐
│  Security Layer                                 │
├─────────────────────────────────────────────────┤
│  ✅ UUID (RFC 4122)                             │
│     - 128-bit random ID                         │
│     - 2^122 possible values                     │
│     - Virtually impossible to guess             │
├─────────────────────────────────────────────────┤
│  ✅ Time-based Expiry                           │
│     - Stored with timestamp                     │
│     - Auto-cleanup after 24 hours               │
│     - Prevents stale data accumulation          │
├─────────────────────────────────────────────────┤
│  ✅ No Authentication Required                  │
│     - Landing page is public                    │
│     - No sensitive data exposed                 │
│     - Only meal nutrition info                  │
├─────────────────────────────────────────────────┤
│  ✅ In-Memory Storage                           │
│     - No database persistence                   │
│     - Auto-cleared on server restart            │
│     - No data retention concerns                │
└─────────────────────────────────────────────────┘
```

## Technology Stack

```
┌──────────────────────────────────────────────────────────┐
│  Frontend                                                │
├──────────────────────────────────────────────────────────┤
│  • Pure HTML5 + CSS3                                     │
│  • No JavaScript required                                │
│  • Responsive design (mobile-first)                      │
│  • CSS Grid for layout                                   │
│  • CSS animations for UX                                 │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│  Backend                                                 │
├──────────────────────────────────────────────────────────┤
│  • Python 3.11                                           │
│  • FastAPI (async web framework)                         │
│  • Pydantic (data validation)                            │
│  • UUID (ID generation)                                  │
│  • datetime (expiry tracking)                            │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│  AI/ML                                                   │
├──────────────────────────────────────────────────────────┤
│  • Pollinations.ai (Gemini access)                       │
│  • Custom prompt engineering                             │
│  • Goal-based meal suggestion                            │
│  • Nutritional constraint enforcement                    │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│  Storage                                                 │
├──────────────────────────────────────────────────────────┤
│  • In-memory dictionary                                  │
│  • No external dependencies                              │
│  • Fast access (O(1) lookup)                             │
│  • Auto-expiry mechanism                                 │
└──────────────────────────────────────────────────────────┘
```

## Performance Characteristics

- **Meal Generation**: ~2-5 seconds (LLM latency)
- **Storage**: < 1ms (in-memory)
- **Page Load**: < 100ms (local HTML generation)
- **Memory**: ~1KB per stored meal
- **Scalability**: Supports thousands of concurrent meals

## Future Enhancements

1. **Image Generation** - AI-generated meal photos
2. **User Ratings** - Thumbs up/down feedback
3. **Meal History** - Track user's past orders
4. **Favorites** - Save preferred meals
5. **Email Delivery** - Send link via email
6. **QR Codes** - Generate scannable codes
7. **Analytics** - Platform preference tracking
8. **A/B Testing** - Optimize meal suggestions

---

**Status**: ✅ Fully Implemented and Tested
**Version**: 1.0
**Last Updated**: January 2026
