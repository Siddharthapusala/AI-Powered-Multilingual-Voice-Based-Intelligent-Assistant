import sys
import os

# Add JARVIS to sys.path to simulate the PYTHONPATH
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

try:
    import fastapi
    print("SUCCESS: FastAPI is installed and importable.")
except ImportError:
    print("ERROR: FastAPI is NOT found in the current environment.")

try:
    from backend.routes.api import router
    print("SUCCESS: Local backend imports are working correctly.")
except ImportError as e:
    print(f"ERROR: Local backend imports failed: {e}")

print(f"Current Python executable: {sys.executable}")
print(f"Search paths: {sys.path}")
