import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Run FastAPI from backend/
fastapi_process = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "backend.main:app", "--reload", "--port", "8000"],
    cwd=BASE_DIR
)

# Run Streamlit from frontend/
streamlit_process = subprocess.Popen(
    [sys.executable, "-m", "streamlit", "run", os.path.join("dashboard", "dashboard.py")],
    cwd=BASE_DIR
)

# Wait for both processes
fastapi_process.wait()
streamlit_process.wait()
