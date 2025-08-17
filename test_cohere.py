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
            model='command-light',
            prompt='Hello',
            max_tokens=5
        )
        print("✅ Cohere API key is working")
    else:
        print("❌ Cohere API key is not configured properly")
except Exception as e:
    print(f"❌ Cohere API error: {e}")