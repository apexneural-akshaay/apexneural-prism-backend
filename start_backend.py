#!/usr/bin/env python3
"""
Startup script for the FastAPI backend server
Run this script to start the FastAPI server with uvicorn
"""

import subprocess
import sys
import os
from pathlib import Path

def check_env_file():
    """Check if .env file exists."""
    backend_dir = Path(__file__).parent
    env_file = backend_dir / ".env"
    
    if not env_file.exists():
        print("WARNING: .env file not found!")
        print("Please create a .env file in the backend directory.")
        print("See backend/README.md for required environment variables.")
        return False
    return True

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    backend_dir = Path(__file__).parent
    requirements_file = backend_dir / "requirements.txt"
    
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            cwd=backend_dir
        )
        print("SUCCESS: Requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Error installing requirements: {e}")
        return False
    return True

def start_server():
    """Start the FastAPI server with uvicorn"""
    print("Starting FastAPI server with uvicorn...")
    backend_dir = Path(__file__).parent
    
    try:
        # Set environment variables
        os.environ['PYTHONPATH'] = str(backend_dir)
        
        # Start the FastAPI app with uvicorn
        # Using uvicorn directly for FastAPI
        subprocess.run(
            [sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "5000"],
            cwd=backend_dir
        )
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"ERROR: Error starting server: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Starting ApexNeural FastAPI Backend")
    print("=" * 50)
    
    # Check if .env file exists (warn but don't exit)
    if not check_env_file():
        print("WARNING: .env file not found. Some features may not work.")
        print("Please create a .env file in the backend directory.")
        print("See backend/README.md for required environment variables.")
        print("Continuing without .env file...")
    
    # Install requirements
    if install_requirements():
        print("\nServer will be available at: http://localhost:5000")
        print("API endpoint: http://localhost:5000/api/sheet-data")
        print("Health check: http://localhost:5000/api/health")
        print("API documentation: http://localhost:5000/docs")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 50)
        start_server()
    else:
        print("ERROR: Failed to install requirements. Please install them manually.")
        sys.exit(1)
