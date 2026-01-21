# Frontend Guide

## 🎨 Beautiful Web Interface for Your Meal Planning Agent

A modern, responsive chat interface for interacting with your AI meal planning agent.

## 🚀 Quick Start

### Option 1: Access via Browser (Recommended)

1. **Start the backend server:**
   ```bash
   python run.py
   ```

2. **Open the frontend in your browser:**
   ```
   http://localhost:8000/app
   ```

### Option 2: Open HTML File Directly

1. **Start the backend server:**
   ```bash
   python run.py
   ```

2. **Open the frontend file:**
   - Navigate to `frontend/index.html`
   - Double-click to open in your default browser
   - Or right-click → Open with → Chrome/Firefox/Edge

## ✨ Features

### 🎯 Interactive Chat Interface
- Real-time conversation with the AI agent
- Beautiful gradient design with smooth animations
- Typing indicators when agent is thinking
- Message history with clear user/agent distinction

### 📊 Rich Meal Plan Display
- Beautifully formatted meal plans
- Day-by-day breakdown
- Detailed nutritional information
- Recipe instructions for each meal

### 🎨 User Experience
- **Welcome Screen**: Quick-start suggestions for common goals
- **Status Indicator**: Shows connection status to backend
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Smooth Animations**: Professional transitions and effects
- **Auto-scroll**: Automatically scrolls to latest messages

### 🔄 Session Management
- Persistent conversation within session
- "New Conversation" button to reset and start fresh
- Session ID automatically generated

## 🎭 How to Use

1. **Start a Conversation:**
   - Click on a quick-start suggestion, OR
   - Type your goal in the input box (e.g., "I want to lose weight")

2. **Answer Questions:**
   - The agent will ask about your preferences
   - Number of days for the meal plan
   - Preferred ingredients
   - Dietary restrictions
   - Calorie targets (for weight loss/muscle gain)

3. **Receive Your Meal Plan:**
   - After gathering information, agent generates a personalized meal plan
   - Plan displays with full nutritional details
   - Each meal includes recipe and reasoning

4. **Reset When Needed:**
   - Click "🔄 New Conversation" to start fresh
   - Previous conversation is cleared

## 🎨 UI Components

### Header
- Title and tagline
- Gradient purple theme
- Connection status indicator

### Chat Area
- User messages (purple bubbles, right-aligned)
- Agent messages (white bubbles, left-aligned)
- Meal plans (green themed with detailed breakdown)

### Input Area
- Text input for messages
- Send button with hover effects
- Enter key support

### Status Bar
- Green dot: Connected and healthy
- Red dot: Connection issues
- Reset button for new conversations

## 🔧 Customization

### Change Colors
Edit the CSS variables in `index.html`:
```css
/* Primary gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Success/meal plan color */
#10b981 (green)
```

### Change API URL
If your backend runs on a different port:
```javascript
const API_BASE_URL = 'http://localhost:YOUR_PORT';
```

### Change Messages
Modify the welcome message:
```html
<div class="welcome-message">
    <h2>Your Custom Welcome!</h2>
    ...
</div>
```

## 📱 Responsive Design

The interface automatically adapts to:
- **Desktop**: Full-width chat (max 900px)
- **Tablet**: Adjusted message widths
- **Mobile**: Full-screen experience with optimized layout

## 🐛 Troubleshooting

### "Disconnected" Status
- Ensure backend is running: `python run.py`
- Check backend is on `http://localhost:8000`
- Verify Ollama is running

### Messages Not Sending
- Check browser console for errors (F12)
- Verify CORS is enabled in backend
- Ensure no firewall blocking localhost

### Meal Plans Not Displaying
- Check backend logs for errors
- Verify Ollama model is loaded
- Ensure ChromaDB is initialized

## 🌟 Tips for Best Experience

1. **Use Chrome or Firefox** for best compatibility
2. **Keep backend running** while using the interface
3. **Be specific** with your goals and preferences
4. **Answer all questions** for best meal plan results
5. **Use reset button** to start completely fresh conversation

## 📸 Features Showcase

- ✅ Modern gradient UI design
- ✅ Smooth animations and transitions
- ✅ Typing indicators
- ✅ Message timestamps
- ✅ Emoji support
- ✅ Markdown-style bold text (**text**)
- ✅ Auto-scrolling to new messages
- ✅ Keyboard shortcuts (Enter to send)
- ✅ Click suggestions to quick-start
- ✅ Beautiful meal plan cards
- ✅ Nutritional information display
- ✅ Connection status monitoring

## 🎯 Example Conversation Flow

1. Click "🎯 Weight Loss" suggestion
2. Agent: "How many days would you like the meal plan to cover?"
3. You: "7 days"
4. Agent: "Do you have any preferred ingredients?"
5. You: "No, but keep it simple"
6. Agent: "What's your daily calorie target?"
7. You: "1800 calories"
8. Agent generates and displays beautiful 7-day meal plan!

Enjoy your beautiful AI meal planning experience! 🍽️✨
