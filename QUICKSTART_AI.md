# Azure OpenAI Integration - Quick Reference

## Quick Start

1. **Update `.env` file** with your Azure OpenAI details:
```bash
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_MODEL_NAME=gpt-4
AZURE_OPENAI_MODEL_VERSION=2024-05-13
AZURE_OPENAI_AUTH_METHOD=managed_identity
```

2. **For local development**, login to Azure:
```bash
az login
```

3. **Run the application**:
```bash
python app.py
```

4. **Test**: Login as `demo` / `demo123` and view the home page

## Key Files

- `azure_openai_service.py` - Azure OpenAI integration service
- `app.py` - Updated with AI recommendation logic
- `templates/index.html` - Displays AI recommendations
- `static/css/style.css` - AI recommendation styling
- `.env` - Configuration (not committed to git)
- `AZURE_OPENAI_SETUP.md` - Detailed setup guide

## How It Works

1. User logs in and visits home page
2. App retrieves user's order history
3. Calls Azure OpenAI with user context
4. AI generates personalized recommendation
5. Recommendation displayed on home page

## Production Deployment

1. Enable Managed Identity on your Azure resource
2. Grant "Cognitive Services OpenAI User" role
3. Set environment variables in Azure configuration
4. Deploy application

## Troubleshooting

- **No recommendation shows**: Check you're logged in and Azure OpenAI is configured
- **Auth errors**: Ensure Managed Identity has proper role assignment
- **API errors**: Verify endpoint URL and deployment name

See [AZURE_OPENAI_SETUP.md](AZURE_OPENAI_SETUP.md) for complete details.
