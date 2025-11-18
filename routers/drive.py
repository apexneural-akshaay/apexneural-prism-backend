"""Google Drive router."""

from fastapi import APIRouter, Path
from fastapi.responses import JSONResponse
from typing import List, Dict
import logging

from services.drive_service import list_drive_files, delete_drive_file

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["drive"])


@router.get("/drive-files")
async def get_drive_files():
    """Return list of files available in the configured Google Drive folder."""
    try:
        files = list_drive_files()
    except Exception as exc:
        logger.exception(f"Error fetching drive files: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to fetch files from Google Drive",
                "details": str(exc)
            }
        )
    
    formatted_files = []
    for file in files:
        formatted_files.append({
            "id": file.get("id"),
            "name": file.get("name"),
            "mimeType": file.get("mimeType"),
            "size": file.get("size"),
            "webViewLink": file.get("webViewLink"),
            "createdTime": file.get("createdTime"),
            "modifiedTime": file.get("modifiedTime")
        })
    
    return {
        "files": formatted_files,
        "total": len(formatted_files)
    }


@router.delete("/drive-files/{file_id}")
async def remove_drive_file(
    file_id: str = Path(..., description="File ID to delete")
):
    """Delete a file from Google Drive by ID."""
    if not file_id:
        return JSONResponse(
            status_code=400,
            content={"error": "File ID is required"}
        )
    
    try:
        delete_drive_file(file_id)
    except Exception as exc:
        logger.exception(f"Error deleting drive file: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to delete file from Google Drive",
                "details": str(exc)
            }
        )
    
    return {"message": "File deleted successfully"}

