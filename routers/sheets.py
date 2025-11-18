"""Google Sheets router."""

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from typing import Optional
import logging

from config.settings import settings
from services.sheets_service import (
    extract_sheet_id,
    get_public_sheet_data,
    process_sheet_data,
    process_final_decision_data
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["sheets"])


@router.get("/sheet-data")
async def get_sheet_data(
    url: Optional[str] = Query(None, description="Google Sheets URL")
):
    """Get Google Sheets data."""
    sheet_url = url or settings.DEFAULT_SHEET_URL
    
    if not sheet_url:
        return JSONResponse(
            status_code=400,
            content={"error": "Sheet URL is required"}
        )
    
    sheet_id = extract_sheet_id(sheet_url)
    if not sheet_id:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid Google Sheets URL"}
        )
    
    data = get_public_sheet_data(sheet_id)
    
    if data is None:
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to fetch sheet data. Make sure the sheet is publicly accessible."}
        )
    
    return process_sheet_data(data)


@router.get("/round1-data")
async def get_round1_data():
    """Get Round 1 interview data from specific Google Sheet."""
    sheet_id = extract_sheet_id(settings.ROUND1_SHEET_URL)
    
    if not sheet_id:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid Google Sheets URL"}
        )
    
    data = get_public_sheet_data(sheet_id)
    
    if data is None:
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to fetch Round 1 data. Make sure the sheet is publicly accessible."}
        )
    
    return process_sheet_data(data)


@router.get("/round2-data")
async def get_round2_data():
    """Get Round 2 interview data from specific Google Sheet."""
    sheet_id = extract_sheet_id(settings.ROUND2_SHEET_URL)
    
    if not sheet_id:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid Google Sheets URL"}
        )
    
    data = get_public_sheet_data(sheet_id)
    
    if data is None:
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to fetch Round 2 data. Make sure the sheet is publicly accessible."}
        )
    
    return process_sheet_data(data)


@router.get("/final-decision-data")
async def get_final_decision_data():
    """Get Final Decision data from specific Google Sheet."""
    sheet_id = extract_sheet_id(settings.FINAL_DECISION_SHEET_URL)
    
    if not sheet_id:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid Google Sheets URL"}
        )
    
    data = get_public_sheet_data(sheet_id)
    
    if data is None:
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to fetch Final Decision data. Make sure the sheet is publicly accessible."}
        )
    
    return process_final_decision_data(data)

