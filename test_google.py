import os
from dotenv import load_dotenv

load_dotenv()

# Test Google API
google_api_key = os.getenv("GOOGLE_API_KEY")
if google_api_key and google_api_key != "your_google_api_key":
    print("✅ Google API key is configured")
else:
    print("❌ Google API key is not configured properly")