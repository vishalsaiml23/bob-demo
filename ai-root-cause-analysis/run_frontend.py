"""
Launch the Streamlit RCA Dashboard.
"""
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    app_file = Path(__file__).parent / "rca_frontend" / "app.py"
    print("🚀 Launching AI-Powered Root Cause Analysis Streamlit Dashboard...")
    print(f"📊 Loading: {app_file}")
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app_file)])
