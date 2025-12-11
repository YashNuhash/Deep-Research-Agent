import os
import sys

# Ensure requirements.txt exists
if not os.path.exists("requirements.txt"):
    raise FileNotFoundError("requirements.txt not found. Please ensure it exists in the root directory.")

try:
    import modal
except ImportError:
    print("Error: 'modal' package not found. Please install it with: pip install modal")
    sys.exit(1)

from dotenv import load_dotenv

# Load local env vars for local testing/deployment context
load_dotenv()

# Define the image with all dependencies
image = (
    modal.Image.debian_slim()
    .pip_install_from_requirements("requirements.txt")
    .pip_install("python-multipart") # Verify explicitly ensuring multipart support
)

app = modal.App("deep-research-agent", image=image)

@app.function(
    image=image,
    secrets=[
        modal.Secret.from_name("deep-research-secrets") # We'll ask user to create this
    ],
    timeout=600 # 10 minutes timeout for long research tasks
)
@modal.asgi_app()
def fastapi_app():
    # Import the FastAPI app instance from server.py
    # This must happen INSIDE the function so it runs in the container
    from server import app as web_app
    return web_app
