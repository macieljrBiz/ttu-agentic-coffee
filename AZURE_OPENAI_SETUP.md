# Azure OpenAI Integration Setup Guide

This guide explains how to configure Azure OpenAI with Managed Identity for AI-powered order recommendations in the Contoso Coffee and Tea application.

## Prerequisites

1. **Azure Subscription** with access to Azure OpenAI Service
2. **Azure AI Foundry Project** (or Azure OpenAI resource)
3. **Managed Identity** configured for your deployment environment
4. Python packages installed (see main README)

## Configuration Steps

### 1. Azure OpenAI Resource Setup

#### Option A: Using Azure AI Foundry

1. Create an AI Foundry project in Azure Portal
2. Deploy a model (e.g., GPT-4 or GPT-4o)
3. Note the following details:
   - Endpoint URL (e.g., `https://your-project.openai.azure.com/`)
   - Deployment name
   - Model name and version

#### Option B: Using Azure OpenAI Service Directly

1. Create an Azure OpenAI resource
2. Deploy a model
3. Note the endpoint and deployment details

### 2. Configure Managed Identity

#### For Azure App Service / Container Apps / Functions

1. Enable System-assigned Managed Identity:
   ```bash
   az webapp identity assign --name <app-name> --resource-group <resource-group>
   ```

2. Grant the Managed Identity access to Azure OpenAI:
   ```bash
   # Get the managed identity principal ID
   principalId=$(az webapp identity show --name <app-name> --resource-group <resource-group> --query principalId -o tsv)
   
   # Assign "Cognitive Services OpenAI User" role
   az role assignment create \
     --role "Cognitive Services OpenAI User" \
     --assignee $principalId \
     --scope /subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.CognitiveServices/accounts/<openai-resource-name>
   ```

#### For Local Development

Use Azure CLI authentication:
```bash
az login
```

The `DefaultAzureCredential` will automatically use your Azure CLI credentials locally.

### 3. Configure Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://your-ai-foundry-endpoint.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_MODEL_NAME=gpt-4
AZURE_OPENAI_MODEL_VERSION=2024-05-13
AZURE_OPENAI_AUTH_METHOD=managed_identity
```

#### Configuration Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `AZURE_OPENAI_ENDPOINT` | Your Azure OpenAI or AI Foundry endpoint | `https://your-resource.openai.azure.com/` |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Name of your model deployment | `gpt-4` |
| `AZURE_OPENAI_API_VERSION` | API version to use | `2024-08-01-preview` |
| `AZURE_OPENAI_MODEL_NAME` | Model name | `gpt-4` or `gpt-4o` |
| `AZURE_OPENAI_MODEL_VERSION` | Model version | `2024-05-13` |
| `AZURE_OPENAI_AUTH_METHOD` | `managed_identity` or `api_key` | `managed_identity` |

### 4. Alternative: API Key Authentication

If you prefer API key authentication over Managed Identity:

1. Get your API key from Azure Portal
2. Update `.env`:
   ```bash
   AZURE_OPENAI_AUTH_METHOD=api_key
   AZURE_OPENAI_API_KEY=your-api-key-here
   ```

⚠️ **Security Warning**: Never commit `.env` file with API keys to version control!

## How It Works

### Feature Overview

The application generates personalized product recommendations using Azure OpenAI based on:
- User's purchase history
- Available product catalog
- User preferences inferred from past orders

### Implementation

1. **Service Module** (`azure_openai_service.py`):
   - Handles Azure OpenAI client initialization
   - Uses `DefaultAzureCredential` for Managed Identity authentication
   - Generates recommendations based on user context

2. **Flask Integration** (`app.py`):
   - Loads environment variables with `python-dotenv`
   - Calls AI service on home page for logged-in users
   - Passes user profile and order history to AI

3. **Frontend Display** (`templates/index.html`):
   - Shows AI recommendation card on home page
   - Only visible to authenticated users
   - Styled with gradient background and AI badge

## Testing Locally

### 1. With Azure CLI Authentication

```bash
# Login to Azure
az login

# Set environment variables
cp .env.example .env
# Edit .env with your Azure OpenAI details

# Run the application
python app.py
```

### 2. With API Key (for testing)

```bash
# Get API key from Azure Portal
# Update .env with api_key auth method
# Run the application
python app.py
```

### 3. Test the Feature

1. Navigate to `http://localhost:5000`
2. Login with a user account (e.g., `demo` / `demo123`)
3. The home page will show a personalized AI recommendation

## Troubleshooting

### Common Issues

#### 1. "Failed to initialize Azure OpenAI service"

**Cause**: Missing or incorrect environment variables

**Solution**:
- Verify `.env` file exists and contains correct values
- Check that `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT_NAME` are set

#### 2. Authentication errors with Managed Identity

**Cause**: Managed Identity not configured or lacks permissions

**Solution**:
- Ensure Managed Identity is enabled on your Azure resource
- Verify role assignment: `Cognitive Services OpenAI User`
- For local testing, use `az login`

#### 3. "Model deployment not found"

**Cause**: Incorrect deployment name

**Solution**:
- Verify deployment name in Azure Portal matches `.env` file
- Check that model is deployed and available

#### 4. No recommendation appears on home page

**Cause**: AI service initialization failed or user not logged in

**Solution**:
- Check application logs for errors
- Ensure you're logged in to see recommendations
- Verify Azure OpenAI service is properly configured

### Debug Mode

Enable detailed logging:

```python
# In azure_openai_service.py, uncomment debug prints
print(f"Endpoint: {self.endpoint}")
print(f"Deployment: {self.deployment_name}")
print(f"Auth method: {self.auth_method}")
```

## Cost Considerations

- Azure OpenAI charges per token (input + output)
- Recommendations are generated once per page load for logged-in users
- Consider implementing caching to reduce API calls
- Monitor usage in Azure Portal

## Production Deployment

### Best Practices

1. **Use Managed Identity**: More secure than API keys
2. **Enable Application Insights**: Monitor AI service calls
3. **Implement Caching**: Cache recommendations for a period
4. **Error Handling**: Graceful fallback if AI service is unavailable
5. **Rate Limiting**: Prevent abuse of AI generation

### Azure Deployment Checklist

- [ ] Deploy to Azure App Service / Container Apps / AKS
- [ ] Enable System-assigned Managed Identity
- [ ] Grant "Cognitive Services OpenAI User" role
- [ ] Set environment variables in Azure configuration
- [ ] Test authentication and recommendation generation
- [ ] Monitor costs and usage in Azure Portal

## Additional Resources

- [Azure OpenAI Service Documentation](https://learn.microsoft.com/azure/cognitive-services/openai/)
- [Azure Managed Identity Documentation](https://learn.microsoft.com/azure/active-directory/managed-identities-azure-resources/)
- [Azure AI Foundry Documentation](https://learn.microsoft.com/azure/ai-studio/)
- [OpenAI Python SDK Documentation](https://github.com/openai/openai-python)

## Support

For issues related to:
- **Azure OpenAI**: Contact Azure Support
- **Application**: Check application logs and GitHub issues
- **Configuration**: Review this guide and `.env.example`
