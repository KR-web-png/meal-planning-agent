# API Key Setup Guide

## ⚠️ Important: Security Update

Your API key was previously hardcoded in `config.py`. This has been fixed. All API keys should now be stored in the `.env` file (which is in `.gitignore` and NOT committed to GitHub).

## For Your Project

1. **Your current `.env` file** (not committed to GitHub):
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```
   
   Update this with your actual Pollinations.ai API key.

2. **For GitHub**, only `.env.example` is committed:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
   
   This shows contributors what keys they need.

---

## For Contributors

When someone clones your project:

### Step 1: Create `.env` file
```bash
cp .env.example .env
```

### Step 2: Get a free Pollinations.ai API key
1. Go to: https://pollinations.ai
2. Sign up (free)
3. Get your API key
4. Copy it

### Step 3: Update `.env`
Edit `.env` and replace:
```env
GEMINI_API_KEY=your_api_key_here
```

With their actual API key:
```env
GEMINI_API_KEY=sk_abc123def456...
```

### Step 4: Run the project
```bash
python run.py
```

---

## Security Checklist ✅

- ✅ API keys NOT in `config.py` (removed)
- ✅ API keys loaded from `.env` (environment variables)
- ✅ `.env` in `.gitignore` (not committed)
- ✅ `.env.example` shows template (committed)
- ✅ Documentation provided for contributors

---

## For GitHub Users

When you regenerate the old API key (recommended), update your `.env`:

```bash
# Your .env (local, not committed)
GEMINI_API_KEY=your_new_api_key
```

---

## What Contributors Can Use

✅ **Yes, they can use Gemini** if they:
1. Clone your GitHub repo
2. Copy `.env.example` to `.env`
3. Get their own free Pollinations.ai API key
4. Add it to their `.env` file

Each contributor uses their own API key - no shared costs!

---

## Setup Instructions in SETUP.md

Make sure to add this to your `SETUP.md`:

```markdown
### 4. Configure API Keys

1. **Get Gemini API key** (free):
   - Go to https://pollinations.ai
   - Sign up and get your API key
   - Or run: `python verify_setup.py` to get instructions

2. **Add to `.env`**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

3. **Verify setup**:
   ```bash
   python verify_setup.py
   ```
```

---

## Cost

- **Pollinations.ai**: FREE (no credit card required)
- **Google Calendar API**: FREE tier available
- **Uber Eats**: No cost (uses web links)

Each contributor can use the project completely free!
