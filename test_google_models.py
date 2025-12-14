from src.core.llm_client import LLMClient
import logging
import sys

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_google_models():
    print("Testing Google Models strict enforcement...")
    client = LLMClient()
    
    if client.provider != "google":
        print(f"Skipping: Provider is {client.provider}")
        return

    # All these should now map to gemma-3-27b-it internally
    models_to_test = ["gemma-3-27b", "gemini-1.5-flash", "default", "gemini-flash-latest"]
    
    for model in models_to_test:
        print(f"\n--- Testing model request: {model} ---")
        try:
            response = client.simple_query("Hello, are you gemma?", model=model)
            print(f"SUCCESS")
            print(f"Response prefix: {response[:50]}...")
        except Exception as e:
            print(f"FAILED: {model} - {e}")

if __name__ == "__main__":
    test_google_models()
