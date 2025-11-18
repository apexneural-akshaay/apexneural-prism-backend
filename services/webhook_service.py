"""Webhook service for external API calls."""

import re
import io
import requests
import logging
from typing import Dict, Any

from config.settings import settings

logger = logging.getLogger(__name__)


def sanitize_role_for_filename(role: str) -> str:
    """Create a safe filename fragment based on the role while preserving spaces."""
    cleaned = re.sub(r'[^A-Za-z0-9\s]+', ' ', role or '')
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned or 'Job'


def forward_file_to_webhook(
    file_content: bytes,
    filename: str,
    role: str,
    job_description: str,
    location: str,
    openings: str,
    close_date: str
) -> Dict[str, Any]:
    """Forward the JD file to the external webhook after renaming it."""
    filename_lower = (filename or '').lower()
    if not filename_lower.endswith('.pdf'):
        raise ValueError("Only PDF files are allowed.")
    
    role_fragment = sanitize_role_for_filename(role)
    new_filename = f"{role_fragment} JD.pdf"
    
    file_stream = io.BytesIO(file_content)
    
    files = {
        'file': (new_filename, file_stream, 'application/pdf')
    }
    data = {
        'role': role,
        'jobDescription': job_description,
        'location': location,
        'openings': openings,
        'closeDate': close_date
    }
    
    try:
        response = requests.post(
            settings.FILE_UPLOAD_WEBHOOK_URL,
            files=files,
            data=data,
            timeout=30
        )
        response.raise_for_status()
        
        logger.info(f"File {new_filename} forwarded to webhook successfully")
        
        return {
            "success": True,
            "status": response.status_code,
            "responseBody": response.text,
            "filename": new_filename
        }
    except requests.RequestException as e:
        logger.exception(f"Error forwarding file to webhook: {e}")
        raise RuntimeError(f"Failed to upload file to external webhook: {e}")


def trigger_webhook(role: str, job_description: str, location: str, openings: str, close_date: str, filename: str) -> Dict[str, Any]:
    """Trigger the main webhook with job requirement data."""
    webhook_payload = {
        "body": {
            "role": role,
            "jobDescription": job_description,
            "location": location,
            "openings": openings,
            "closeDate": close_date
        },
        "file": {
            "name": filename
        }
    }
    
    webhook_result = {"success": False, "status": None}
    
    try:
        response = requests.post(
            settings.WEBHOOK_URL,
            json=webhook_payload,
            timeout=15
        )
        webhook_result["status"] = response.status_code
        response.raise_for_status()
        webhook_result["success"] = True
        webhook_result["responseBody"] = response.text
        
        logger.info(f"Webhook triggered successfully with status {response.status_code}")
        
    except requests.RequestException as req_exc:
        logger.exception(f"Error triggering webhook: {req_exc}")
        webhook_result["error"] = str(req_exc)
    
    return webhook_result

