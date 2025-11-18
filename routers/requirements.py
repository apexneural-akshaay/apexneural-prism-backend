"""Job requirements router."""

from fastapi import APIRouter, File, UploadFile, Form
from fastapi.responses import JSONResponse
from typing import Optional
import logging

from services.webhook_service import (
    forward_file_to_webhook,
    trigger_webhook
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["requirements"])


@router.post("/submit-requirement")
async def submit_requirement(
    role: str = Form(..., description="Job role"),
    job_description: str = Form(..., description="Job description"),
    location: str = Form(..., description="Job location"),
    openings: str = Form(..., description="Number of openings"),
    close_date: str = Form(..., description="Close date"),
    jd_file: UploadFile = File(..., description="JD file (PDF)")
):
    """Forward the JD file to an external webhook and trigger the data webhook."""
    # Validate required fields
    role = role.strip()
    job_description = job_description.strip()
    location = location.strip()
    openings = openings.strip()
    close_date = close_date.strip()
    
    if not role or not job_description or not location or not openings or not close_date:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Missing required fields. Ensure role, job description, location, openings, close date, and JD file are provided."
            }
        )
    
    if not jd_file:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Missing required fields. Ensure role, job description, location, and JD file are provided."
            }
        )
    
    # Validate file type
    if not jd_file.filename or not jd_file.filename.lower().endswith('.pdf'):
        return JSONResponse(
            status_code=400,
            content={"error": "Only PDF files are allowed"}
        )
    
    # Read file content
    try:
        file_content = await jd_file.read()
    except Exception as exc:
        logger.exception(f"Error reading file: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to read file",
                "details": str(exc)
            }
        )
    
    # Forward file to webhook
    try:
        file_result = forward_file_to_webhook(
            file_content=file_content,
            filename=jd_file.filename,
            role=role,
            job_description=job_description,
            location=location,
            openings=openings,
            close_date=close_date
        )
    except Exception as exc:
        logger.exception(f"Error forwarding file to webhook: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to upload file to external webhook",
                "details": str(exc)
            }
        )
    
    # Trigger main webhook
    webhook_payload = {
        "body": {
            "role": role,
            "jobDescription": job_description,
            "location": location,
            "openings": openings,
            "closeDate": close_date
        },
        "file": {
            "name": file_result["filename"]
        }
    }
    
    webhook_result = trigger_webhook(
        role=role,
        job_description=job_description,
        location=location,
        openings=openings,
        close_date=close_date,
        filename=file_result["filename"]
    )
    
    status_code = 200 if webhook_result["success"] else 207
    
    return JSONResponse(
        status_code=status_code,
        content={
            "message": "Job requirement processed",
            "fileUpload": file_result,
            "webhook": webhook_result,
            "payload": webhook_payload
        }
    )

