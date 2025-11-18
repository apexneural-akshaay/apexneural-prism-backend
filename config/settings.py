"""Application settings loaded from environment variables."""

import os
import json
from typing import Optional
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application settings."""
    
    # Google Drive Configuration
    GOOGLE_DRIVE_FOLDER_ID: str = os.getenv(
        "GOOGLE_DRIVE_FOLDER_ID",
        "1-lfiVzx3ASqDWGOJur4EQTRi0DskjsNO"
    )
    
    # Google Service Account Info (JSON string)
    GOOGLE_SERVICE_ACCOUNT_INFO: str = os.getenv(
        "GOOGLE_SERVICE_ACCOUNT_INFO",
        ""
    )
    
    # Webhook URLs
    FILE_UPLOAD_WEBHOOK_URL: str = os.getenv(
        "FILE_UPLOAD_WEBHOOK_URL",
        "https://automation.apexneural.cloud/webhook/e286d121-d723-4446-9bf6-96f8451c2375"
    )
    
    WEBHOOK_URL: str = os.getenv(
        "WEBHOOK_URL",
        "https://automation.apexneural.cloud/webhook/abba49cb-ad41-40f6-a911-3803e1d83cf6"
    )
    
    # Google Sheets URLs
    DEFAULT_SHEET_URL: str = os.getenv(
        "DEFAULT_SHEET_URL",
        "https://docs.google.com/spreadsheets/d/1xVhgmb0sMf4rG6KPbWFBBeraVRKy5t7mhmckltV6yNU/edit?usp=sharing"
    )
    
    ROUND1_SHEET_URL: str = os.getenv(
        "ROUND1_SHEET_URL",
        "https://docs.google.com/spreadsheets/d/1UGq1pKQq4uJU7kVJ-kvNT3tMMFj5TFSZBsqm04vee-c/edit?usp=sharing"
    )
    
    ROUND2_SHEET_URL: str = os.getenv(
        "ROUND2_SHEET_URL",
        "https://docs.google.com/spreadsheets/d/1O-YHT6UYlJZKBoEQ9cd2H-gSDqCnjk7JDA0m1dFXAUo/edit?usp=sharing"
    )
    
    FINAL_DECISION_SHEET_URL: str = os.getenv(
        "FINAL_DECISION_SHEET_URL",
        "https://docs.google.com/spreadsheets/d/1xVhgmb0sMf4rG6KPbWFBBeraVRKy5t7mhmckltV6yNU/edit?usp=sharing"
    )
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "5000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

    # API Base URL (used for logging and external references)
    API_BASE_URL: str = os.getenv("API_BASE_URL", f"http://{HOST}:{PORT}")
    
    def get_service_account_info(self) -> dict:
        """Parse and return service account info as dictionary."""
        if not self.GOOGLE_SERVICE_ACCOUNT_INFO:
            raise ValueError("GOOGLE_SERVICE_ACCOUNT_INFO is not set in environment variables")
        
        try:
            return json.loads(self.GOOGLE_SERVICE_ACCOUNT_INFO)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in GOOGLE_SERVICE_ACCOUNT_INFO: {e}")


# Create global settings instance
settings = Settings()

