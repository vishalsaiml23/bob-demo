"""
Launch the FastAPI RCA Backend Server.
"""
import uvicorn
from rca_backend.main import app

if __name__ == "__main__":
    print("🚀 Starting AI-Powered Root Cause Analysis Backend (FastAPI)...")
    print("📡 Documentation available at: http://127.0.0.1:8000/docs")
    uvicorn.run("rca_backend.main:app", host="127.0.0.1", port=8000, reload=True)
