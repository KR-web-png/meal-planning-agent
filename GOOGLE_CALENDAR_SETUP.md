# Google Calendar Integration Setup Guide

This guide will help you set up Google Calendar integration for meal preparation reminders.

## Prerequisites

- A Google account
- Python environment with required packages installed

## Step 1: Install Required Packages

```bash
pip install -r requirements.txt
```

## Step 2: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Name it something like "Meal Planning Agent"

## Step 3: Enable Google Calendar API

1. In the Google Cloud Console, go to **APIs & Services** > **Library**
2. Search for "Google Calendar API"
3. Click on it and press **Enable**

## Step 4: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - Choose **External** user type
   - Fill in app name: "Meal Planning Agent"
   - Add your email as developer contact
   - Save and continue through the scopes (no need to add any)
   - Add your email as a test user
4. Back to creating credentials:
   - Application type: **Desktop app**
   - Name: "Meal Planning Desktop Client"
   - Click **Create**
5. Download the JSON file
6. Rename it to `credentials.json`
7. Place it in the root directory of your meal planning agent project

## Step 5: Configure Your Application

Edit your `.env` file or update `config.py`:

```bash
# Google Calendar Configuration
GOOGLE_CALENDAR_ENABLED=true
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json

# Notification Configuration
NOTIFICATIONS_ENABLED=true
NOTIFICATION_TYPE=console
```

## Step 6: First-Time Authentication

When you first run the application with calendar integration enabled:

1. Start your server:
   ```bash
   python run.py
   ```

2. The application will automatically open your browser for authentication
3. Log in with your Google account
4. Grant the requested permissions
5. The authentication token will be saved in `token.json`

**Note:** You only need to authenticate once. The token will be refreshed automatically.

## Step 7: Test the Integration

Create a meal plan through the chat interface, and the system will:
- Add events to your Google Calendar
- Set up popup and email reminders
- Schedule console notifications (for testing)

## Customizing Reminder Times

Edit the `default_prep_times` in `config.py` or your `.env` file:

```python
DEFAULT_PREP_TIMES='{"breakfast": 20, "lunch": 30, "dinner": 45, "snack": 10}'
```

Values are in minutes before meal time.

## Notification Types

Currently supported notification types:

- **console**: Logs notifications to the console (for development/testing)
- **email**: Email notifications (requires Gmail setup - coming soon)
- **browser**: Browser push notifications (requires frontend integration - coming soon)

## API Endpoints

### Get Scheduled Notifications
```http
GET /notifications/scheduled
```

### Cancel a Notification
```http
POST /notifications/cancel/{job_id}
```

### Enable Calendar Service
```http
POST /calendar/enable
```

## Troubleshooting

### "Credentials file not found"
- Make sure `credentials.json` is in the project root directory
- Check the path in your configuration

### "Failed to create calendar event"
- Verify your Google Calendar API is enabled
- Check that you've granted calendar permissions
- Ensure your token hasn't expired (delete `token.json` and re-authenticate)

### No notifications appearing
- Check that `NOTIFICATIONS_ENABLED=true` in your config
- Verify the notification service started (check console logs)
- Ensure meal times are in the future

## Security Notes

⚠️ **Important Security Considerations:**

- Never commit `credentials.json` to version control
- Never commit `token.json` to version control
- Add both files to your `.gitignore`:
  ```
  credentials.json
  token.json
  ```

## Disabling Calendar Integration

To disable Google Calendar integration:

1. Set `GOOGLE_CALENDAR_ENABLED=false` in your `.env` file
2. Notifications will still work without calendar integration

## Additional Resources

- [Google Calendar API Documentation](https://developers.google.com/calendar/api/guides/overview)
- [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app)
