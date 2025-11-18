"""Google Sheets service for data operations."""

import re
import csv
import io
import requests
import logging
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)


def extract_sheet_id(url: str) -> Optional[str]:
    """Extract the Google Sheets ID from the URL."""
    pattern = r'/spreadsheets/d/([a-zA-Z0-9-_]+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    return None


def get_public_sheet_data(sheet_id: str, range_name: str = "Sheet1") -> Optional[List[List[str]]]:
    """Fetch data from a public Google Sheet using CSV export."""
    try:
        # Use the CSV export URL for public sheets
        csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid=0"
        
        response = requests.get(csv_url, timeout=30)
        response.raise_for_status()
        
        # Parse CSV data properly using Python's CSV parser
        csv_content = response.text
        logger.debug(f"CSV content length: {len(csv_content)}")
        
        csv_reader = csv.reader(io.StringIO(csv_content))
        data = []
        
        for row_index, row in enumerate(csv_reader):
            # Clean up each cell and handle empty cells
            cleaned_row = [cell.strip() if cell else '' for cell in row]
            data.append(cleaned_row)
            
            # Log first few rows for debugging
            if row_index < 3:
                logger.debug(f"Row {row_index}: {cleaned_row}")
        
        logger.info(f"Total rows parsed: {len(data)}")
        return data
        
    except Exception as e:
        logger.exception(f"Error fetching sheet data: {e}")
        return None


def process_sheet_data(data: List[List[str]]) -> Dict[str, Any]:
    """Process raw sheet data into structured format."""
    if not data or len(data) == 0:
        return {"headers": [], "rows": [], "total_rows": 0}
    
    headers = data[0]
    rows = data[1:] if len(data) > 1 else []
    
    # Filter out empty rows
    filtered_rows = []
    for row in rows:
        # Check if row has any non-empty values
        if any(cell.strip() for cell in row if cell):
            # Pad row to match header length
            while len(row) < len(headers):
                row.append('')
            filtered_rows.append(row)
    
    return {
        "headers": headers,
        "rows": filtered_rows,
        "total_rows": len(filtered_rows)
    }


def process_final_decision_data(data: List[List[str]]) -> Dict[str, Any]:
    """Process final decision data with specific column filtering."""
    if not data or len(data) == 0:
        return {"headers": [], "rows": [], "total_rows": 0}
    
    original_headers = data[0]
    rows = data[1:] if len(data) > 1 else []
    
    required_columns = [
        "Name",
        "Email",
        "Phone",
        "Role Applying",
        "Resume Link",
        "Final Decision",
        "Last Updated"
    ]
    
    column_indices = []
    for header in required_columns:
        try:
            column_indices.append(original_headers.index(header))
        except ValueError:
            column_indices.append(None)
    
    if column_indices[required_columns.index("Final Decision")] is None:
        return {"headers": required_columns, "rows": [], "total_rows": 0}
    
    filtered_rows = []
    final_decision_index = column_indices[required_columns.index("Final Decision")]
    
    for row in rows:
        while len(row) < len(original_headers):
            row.append('')
        
        final_decision_value = row[final_decision_index].strip().lower() if row[final_decision_index] else ''
        if final_decision_value != 'accepted':
            continue
        
        selected_row = []
        for index in column_indices:
            if index is not None and index < len(row):
                selected_row.append(row[index])
            else:
                selected_row.append('')
        
        filtered_rows.append(selected_row)
    
    return {
        "headers": required_columns,
        "rows": filtered_rows,
        "total_rows": len(filtered_rows)
    }

