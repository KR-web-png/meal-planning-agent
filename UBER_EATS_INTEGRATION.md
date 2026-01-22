# Uber Eats Integration Guide

## Overview

The Meal Planning Agent now integrates with Uber Eats to help users order restaurant meals that align with their nutritional goals. This feature uses AI to suggest appropriate meals and generates direct links to Uber Eats for easy ordering.

## How It Works

### User Flow

1. **After Meal Plan Creation**: Once a meal plan is generated and calendar setup is complete (or skipped), the agent asks if you'd like to order from Uber Eats
2. **Location Request**: If you say yes, the agent asks for your city or zip code
3. **Meal Suggestion**: The AI suggests a restaurant meal that:
   - Aligns with your goals (weight loss, muscle gain, health, etc.)
   - Respects your dietary restrictions and allergies
   - Matches your calorie targets
   - Includes preferred ingredients
4. **Order or Browse**: You can either order the suggested meal or ask for different suggestions
5. **Direct Link**: Click the Uber Eats link to find and order the meal

### Example Conversation

```
Agent: Would you like to order a meal from Uber Eats?
User: Yes

Agent: Great! Please provide your city or zip code:
User: New York, NY

Agent: 🍽️ Restaurant Meal Suggestion

**Grilled Chicken Caesar Salad**
Fresh romaine lettuce with grilled chicken breast, parmesan, and light Caesar dressing

📊 Nutritional Information:
• Calories: 450 kcal
• Protein: 38g
• Carbs: 22g
• Fats: 18g

✅ Why this meal: High protein supports muscle maintenance during weight loss while keeping calories controlled

🛵 Ready to order? Click the link below to find this meal on Uber Eats:
https://www.ubereats.com/search?q=Grilled+Chicken+Caesar+Salad

Would you like to order this meal, or would you prefer a different suggestion?

User: I'd like something different

Agent: Sure! Here's another option:
[New meal suggestion...]
```

## Features

### AI-Powered Suggestions

- **Goal-Aligned**: Meals are suggested based on your specific goals
  - Weight Loss: 400-600 calories, lean protein
  - Muscle Gain: 600-900 calories, high protein (35-50g)
  - Health: 500-700 calories, balanced
  - Sports: 600-850 calories, energy-focused

- **Restriction-Aware**: Respects all dietary restrictions and allergies
- **Preference-Based**: Prioritizes your preferred ingredients
- **Variety**: Won't suggest the same meal twice in a session

### Nutritional Information

Each suggestion includes:
- Meal name and description
- Estimated calories
- Protein, carbs, and fats (in grams)
- Explanation of why it fits your goals

### Easy Ordering

- **Location-Specific Links**: URLs include both meal name and user location
- **Pre-filled Search**: Meal name and location automatically added
- **Targeted Results**: Shows restaurants in your area offering the meal
- **Quick Ordering**: Browse → Select Restaurant → Add to Cart → Checkout

## Configuration

### Enable/Disable Feature

In `config.py`:
```python
# Uber Eats Configuration
uber_eats_enabled: bool = True
uber_eats_base_url: str = "https://www.ubereats.com/search"
```

Set `uber_eats_enabled = False` to disable this feature.

### Customization

The feature uses your existing preferences:
- User goals
- Dietary restrictions
- Allergies
- Preferred/disliked ingredients
- Calorie targets

## Technical Details

### Architecture

**UberEatsService** (`agent/tools/uber_eats_service.py`):
- Uses LLM to generate meal suggestions
- Formats suggestions with nutritional info
- Generates Uber Eats search URLs

**Conversation Phases**:
- `AWAITING_UBER_EATS_CONFIRMATION`: Waiting for yes/no to ordering
- `AWAITING_USER_LOCATION`: Waiting for city/zip code
- `AWAITING_MEAL_FEEDBACK`: Waiting for order confirmation or new suggestion request

### API Approach

This integration uses **Option 3** (No External API):
- ✅ Completely free (no API costs)
- ✅ No rate limits
- ✅ Works immediately
- ✅ LLM generates appropriate suggestions
- ✅ Deep links to Uber Eats with pre-filled search

**Why not use Uber Eats API?**
- Uber Eats has no public API for third-party integrations
- Alternative APIs (Yelp, Google Places) have costs or limitations
- This approach provides excellent user experience without dependencies

### URL Generation

URLs are generated using city-specific format when possible:
```
https://www.ubereats.com/city/[city-slug]?q=[meal-name]
```

Or general feed format as fallback:
```
https://www.ubereats.com/feed?q=[meal-name]
```

Examples:
- Location: "Los Angeles, CA"
- Meal: "Grilled Chicken Caesar Salad"
- URL: `https://www.ubereats.com/city/los-angeles-ca?q=Grilled+Chicken+Caesar+Salad`

Location formatting:
- "New York, NY" → `new-york-ny`
- "Chicago" → `chicago`
- "90210" (zip code) → Falls back to `/feed?q=meal`

## Limitations & Workarounds

### ⚠️ Important: Delivery Address Required

**The Challenge**: 
Uber Eats requires users to enter their delivery address on the platform before showing restaurants. **We cannot pre-fill this via URL** - it's a limitation of Uber Eats' system (no public API).

**What Happens**:
1. User clicks our link
2. If not logged in or address not set → Uber Eats asks for delivery address
3. User enters address manually
4. Then sees search results for the meal

**Our Workaround**:
✅ Provide user's location in the instructions
✅ Use city-specific URLs when possible
✅ Clear step-by-step guidance
✅ Show expected address in message

### Other Current Limitations

1. **No Real-Time Menu Data**: Suggestions are AI-generated, not from actual restaurant menus
2. **Availability**: Suggested meals may not be available in all locations
3. **Price Information**: No pricing data is provided
4. **Restaurant Selection**: User must browse and select specific restaurant on Uber Eats
5. **Nutritional Accuracy**: Estimates based on typical meals, not specific restaurant data

## Best Practices

### For Users

1. **Be Specific with Location**: Provide city and state/zip for better results
2. **Try Multiple Suggestions**: If first suggestion isn't available, request another
3. **Verify Nutritional Info**: Restaurant meals may vary from estimates
4. **Check Restaurant Details**: Review restaurant ratings and reviews on Uber Eats

### For Developers

1. **Monitor Suggestions**: Track which meals are commonly suggested
2. **Update Prompts**: Refine LLM prompts based on user feedback
3. **Add More Goals**: Extend calorie guidance for new goal types
4. **Enhance Formatting**: Improve meal suggestion message formatting

## Future Enhancements

Potential improvements:
- Integration with Google Places API for real restaurant data
- Price range estimates
- Restaurant ratings in suggestions
- Multi-meal ordering support
- Dietary restriction verification
- Popular meals database
- User feedback on suggestions

## Troubleshooting

### Issue: No suggestions generated
**Solution**: Check that LLM client is working and user preferences are set

### Issue: Uber Eats link doesn't work
**Solution**: Ensure URL is properly encoded and base URL is correct

### Issue: Suggested meal doesn't match goals
**Solution**: Review and refine the suggestion prompt in `uber_eats_service.py`

### Issue: User stuck in ordering loop
**Solution**: Check conversation phase transitions in `api.py`

## Code References

- Service: `agent/tools/uber_eats_service.py`
- API Handler: `app/api.py` (lines ~445-570)
- Config: `config.py`
- State Management: `agent/state.py`
- Frontend: `frontend/index.html` (link rendering)
