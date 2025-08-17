# API Setup Guide for CV Match Chatbot

## Overview

This guide provides detailed instructions on how to obtain and configure the required API keys for the CV Match Chatbot system. The system uses two main APIs:

1. **Google Generative AI API** - For embeddings and semantic search
2. **Cohere API** - For large language model capabilities (optional, for enhanced responses)

## Google API Setup

### Step 1: Create a Google Cloud Project

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. Click on "Select a project" dropdown at the top
4. Click "New Project"
5. Enter a project name (e.g., "cv-match-chatbot")
6. Click "Create"

### Step 2: Enable the Generative AI API

1. In the Google Cloud Console, navigate to "APIs & Services" > "Library"
2. Search for "Generative Language API" or "AI Platform API"
3. Click on the API and then click "Enable"
4. Wait for the API to be enabled (this may take a few minutes)

### Step 3: Create API Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "API Key"
3. Copy the generated API key
4. (Optional) Click "Restrict Key" to add restrictions for security:
   - Under "API restrictions", select "Restrict key"
   - Choose "Generative Language API" from the list
   - Click "Save"

### Step 4: Configure Billing (Required)

**Important**: Google's Generative AI API requires a billing account to be set up, even for free tier usage.

1. Go to "Billing" in the Google Cloud Console
2. Click "Link a billing account" or "Create billing account"
3. Follow the prompts to add a payment method
4. Note: The API has a generous free tier, so you likely won't be charged for typical usage

## Cohere API Setup

### Step 1: Create a Cohere Account

1. Go to [Cohere's website](https://cohere.ai/)
2. Click "Sign Up" or "Get Started"
3. Create an account using your email or Google/GitHub account
4. Verify your email address if required

### Step 2: Get Your API Key

1. After logging in, go to your [Cohere Dashboard](https://dashboard.cohere.ai/)
2. Navigate to "API Keys" section
3. Copy your API key (it should start with something like "co-...")
4. Note: Cohere provides free tier access with generous limits

## Configuration

### Update the .env File

1. Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_actual_google_api_key_here
CO_API_KEY=your_actual_cohere_api_key_here
```

### Example .env File

```env
GOOGLE_API_KEY=AIzaSyBxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
CO_API_KEY=co-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Testing Your Setup

### Test Google API

You can test your Google API key with this Python script:

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Test Google API
google_api_key = os.getenv("GOOGLE_API_KEY")
if google_api_key and google_api_key != "your_google_api_key":
    print("✅ Google API key is configured")
else:
    print("❌ Google API key is not configured properly")
```

### Test Cohere API

You can test your Cohere API key with this Python script:

```python
import os
from dotenv import load_dotenv
import cohere

load_dotenv()

# Test Cohere API
try:
    co_api_key = os.getenv("CO_API_KEY")
    if co_api_key and co_api_key != "your_cohere_api_key":
        co = cohere.Client(co_api_key)
        # Simple test
        response = co.generate(
            model=\'command-light\',
            prompt=\'Hello\',
            max_tokens=5
        )
        print("✅ Cohere API key is working")
    else:
        print("❌ Cohere API key is not configured properly")
except Exception as e:
    print(f"❌ Cohere API error: {e}")
```

## Pricing Information

### Google Generative AI API

- **Free Tier**: Generous free quota for embeddings and text generation
- **Paid Tier**: Pay-per-use pricing after free tier limits
- **Typical Cost**: Very low for small to medium applications
- **Documentation**: [Google AI Pricing](https://ai.google.dev/pricing)

### Cohere API

- **Free Tier**: 100 API calls per minute, 1000 per month for trial
- **Paid Tier**: Various plans starting from $20/month
- **Typical Cost**: Reasonable for most applications
- **Documentation**: [Cohere Pricing](https://cohere.ai/pricing)

## Security Best Practices

1. **Never commit API keys to version control**
2. **Use environment variables** (`.env` files)
3. **Restrict API keys** where possible (IP restrictions, API restrictions)
4. **Monitor usage** regularly to detect any unusual activity
5. **Rotate keys** periodically for enhanced security

## Troubleshooting

### Common Issues

1. **"API key not valid"**
   - Double-check that you copied the key correctly
   - Ensure there are no extra spaces or characters
   - Verify the API is enabled in Google Cloud Console

2. **"Billing account required"**
   - Set up billing in Google Cloud Console
   - Even free tier usage requires a billing account

3. **"Quota exceeded"**
   - Check your API usage in the respective dashboards
   - Consider upgrading to a paid plan if needed

4. **"Permission denied"**
   - Ensure the API is enabled for your project
   - Check that your API key has the necessary permissions

### Getting Help

- **Google AI**: [Google AI Support](https://ai.google.dev/docs)
- **Cohere**: [Cohere Documentation](https://docs.cohere.ai/)
- **Project Issues**: Check the project's GitHub repository for common issues

## Alternative Options

If you prefer not to use these specific APIs, the system can be modified to work with:

- **OpenAI API** (for embeddings and LLM)
- **Hugging Face Transformers** (for local models)
- **Azure OpenAI Service**
- **AWS Bedrock**

The modular design of the system makes it relatively easy to swap out different API providers.

