"""Google Drive service for file operations."""

import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict, Optional
import logging

from config.settings import settings

logger = logging.getLogger(__name__)

# Global cache for credentials and service
_drive_credentials = None
_drive_service = None


def get_drive_credentials():
    """Get or create Google Drive credentials."""
    global _drive_credentials
    
    if _drive_credentials:
        return _drive_credentials
    
    try:
        service_account_info = settings.get_service_account_info()
        _drive_credentials = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=['https://www.googleapis.com/auth/drive']
        )
        logger.info("Google Drive credentials loaded successfully")
    except Exception as exc:
        logger.exception("Failed to load Drive credentials: %s", exc)
        raise
    
    return _drive_credentials


def get_drive_service():
    """Get or create Google Drive service instance."""
    global _drive_service
    
    if _drive_service is None:
        credentials = get_drive_credentials()
        _drive_service = build('drive', 'v3', credentials=credentials)
        logger.info("Google Drive service initialized")
    
    return _drive_service


def list_drive_files() -> List[Dict]:
    """List all files in the configured Google Drive folder."""
    drive = get_drive_service()
    
    try:
        query = (
            f"'{settings.GOOGLE_DRIVE_FOLDER_ID}' in parents and trashed = false"
            if settings.GOOGLE_DRIVE_FOLDER_ID
            else "trashed = false"
        )
        
        request = drive.files().list(
            q=query,
            fields="files(id, name, mimeType, size, webViewLink, createdTime, modifiedTime)",
            pageSize=1000
        )
        
        files = []
        while request is not None:
            response = request.execute()
            files.extend(response.get('files', []))
            request = drive.files().list_next(
                previous_request=request,
                previous_response=response
            )
        
        logger.info(f"Retrieved {len(files)} files from Google Drive")
        return files
        
    except HttpError as http_error:
        logger.exception("Drive list failed: %s", http_error)
        raise RuntimeError(f"Google Drive list failed: {http_error}")


def delete_drive_file(file_id: str) -> None:
    """Delete a file from Google Drive by ID."""
    if not file_id:
        raise ValueError("File ID is required")
    
    drive = get_drive_service()
    
    try:
        drive.files().delete(fileId=file_id).execute()
        logger.info(f"File {file_id} deleted successfully from Google Drive")
    except HttpError as http_error:
        logger.exception("Drive delete failed: %s", http_error)
        raise RuntimeError(f"Google Drive delete failed: {http_error}")

