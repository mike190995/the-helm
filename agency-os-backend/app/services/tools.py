import logging
import json
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from .secrets import get_secret

logger = logging.getLogger(__name__)

from .google_utils import get_workspace_service

# --- TOOLS ---

def calculate_quote(service_type: str, complexity: str = "medium"):
    """
    Calculates an estimate, supporting multi-service bundles and discounts.
    """
    logger.info(f"🔧 TOOL CALLED: calculate_quote({service_type}, {complexity})")
    
    # Internal Price Book DATA
    price_book = {
        "google workspace automation": 3500,
        "google analytics & dashboard": 3500,
        "seo/sem foundation": 4000,
        "brand identity starter": 6000,
        "application starter": 8000, 
        "mobile app": 8000,
        "app": 8000,
        "ios app": 8500,
        "android app": 8500,
        "branding": 1500,
        "web design": 2500,
        "website": 2500,
        "marketing": 1000,
        "e-commerce platform": 15000,
        "generic ai agent": 7000,
        "multi-app integration": 2000
    }
    
    multipliers = {
        "low": 0.8,
        "medium": 1.0,
        "high": 2.5
    }
    
    mapping_overrides = {
        "ai": "google workspace automation",
        "monitoring": "google workspace automation",
        "chatbot": "google workspace automation",
        "dashboard": "google analytics & dashboard",
        "e-commerce": "e-commerce platform",
        "seo": "seo/sem foundation",
        "integration": "multi-app integration"
    }

    services = [s.strip().lower() for s in service_type.split(',')]
    individual_quotes = []
    total_base = 0
    multiplier = multipliers.get(complexity.lower(), 1.0)

    for s in services:
        item_base = 0
        matched_name = "Custom Service"
        
        # Check overrides
        for keyword, internal_key in mapping_overrides.items():
            if keyword in s:
                item_base = price_book[internal_key]
                matched_name = internal_key.title()
                break
        
        if item_base == 0:
            for key, price in price_book.items():
                if key in s:
                    item_base = price
                    matched_name = key.title()
                    break
        
        if item_base == 0:
            item_base = price_book["google workspace automation"]
            matched_name = "Custom Automation"
            
        total_base += item_base
        individual_quotes.append(f"{matched_name}: ${item_base * multiplier:,.2f}")

    # Bundle Discount Logic
    discount = 0.0
    discount_name = ""
    if len(services) >= 3:
        discount = 0.15
        discount_name = "Admiral's Bundle Discount (15%)"
    elif len(services) == 2:
        discount = 0.05
        discount_name = "Duo-Package Discount (5%)"

    subtotal = total_base * multiplier
    savings = subtotal * discount
    final_total = subtotal - savings

    response = "Quote Breakdown (TTD):\n" + "\n".join(individual_quotes)
    if discount > 0:
        response += f"\n\n---"
        response += f"\nSubtotal: ${subtotal:,.2f}"
        response += f"\n{discount_name}: -${savings:,.2f}"
        response += f"\n**Grand Total: ${final_total:,.2f}**"
    else:
        response += f"\n\n**Total Estimate: ${subtotal:,.2f}**"
    
    return response

def list_drive_files(folder_id: str = None, limit: int = 10):
    """
    Lists files in a specific Google Drive folder.
    """
    logger.info(f"🔧 TOOL CALLED: list_drive_files(folder_id={folder_id})")
    scop = ['https://www.googleapis.com/auth/drive.readonly']
    service = get_workspace_service('drive', 'v3', scop)
    
    if not service:
        return "Error: Could not authenticate with Drive API."

    query = "'me' in owners and trashed=false"
    if folder_id:
        query += f" and '{folder_id}' in parents"
        
    try:
        results = service.files().list(
            q=query, pageSize=limit, fields="nextPageToken, files(id, name, mimeType)"
        ).execute()
        files = results.get('files', [])
        
        if not files:
            return "No files found."
            
        file_list = "\n".join([f"- {f['name']} ({f['mimeType']}) [ID: {f['id']}]" for f in files])
        return f"Found files:\n{file_list}"
        
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        return f"Error listing drive files: {e}"

def read_sheet_cell(spreadsheet_id: str, range_name: str):
    """
    Reads a specific range (or cell) from a Google Sheet.
    Example range: 'Sheet1!A1:B2'
    """
    logger.info(f"🔧 TOOL CALLED: read_sheet_cell({spreadsheet_id}, {range_name})")
    scop = ['https://www.googleapis.com/auth/spreadsheets.readonly']
    service = get_workspace_service('sheets', 'v4', scop)
    
    if not service:
        return "Error: Could not authenticate with Sheets API."
        
    try:
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
        values = result.get('values', [])
        
        if not values:
            return "No data found."
            
        return f"Data in {range_name}: {values}"
    except Exception as e:
        logger.error(f"Error reading sheet: {e}")
        return f"Error reading sheet: {e}"

def append_sheet_row(spreadsheet_id: str, range_name: str, values: list):
    """
    Appends a row of data to a Google Sheet.
    Values should be a list of strings/numbers.
    """
    logger.info(f"🔧 TOOL CALLED: append_sheet_row({spreadsheet_id}, {range_name}, {values})")
    scop = ['https://www.googleapis.com/auth/spreadsheets']
    service = get_workspace_service('sheets', 'v4', scop)
    
    if not service:
        return "Error: Could not authenticate with Sheets API."

    try:
        body = {
            'values': [values]
        }
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id, range=range_name,
            valueInputOption="USER_ENTERED", body=body
        ).execute()
        
        updates = result.get('updates', {})
        return f"Success! {updates.get('updatedCells')} cells updated."
        
    except Exception as e:
        logger.error(f"Error appending to sheet: {e}")
        return f"Error appending to sheet: {e}"

from .whatsapp import upload_whatsapp_media_sync, send_whatsapp_document_sync

def send_file_via_whatsapp(recipient_id: str, file_path: str, caption: str = "Here is your document from The Helm."):
    """
    Uploads a local file and sends it to a user.
    """
    logger.info(f"🔧 TOOL CALLED: send_file_via_whatsapp(to={recipient_id}, path={file_path})")
    
    if not os.path.exists(file_path):
        return f"Error: File {file_path} not found."

    # Determine mime-type based on extension
    ext = os.path.splitext(file_path)[1].lower()
    mime_type = "application/pdf" if ext == ".pdf" else "application/octet-stream"

    # Synchronous Execution
    media_id = upload_whatsapp_media_sync(file_path, mime_type)
    if not media_id:
        return "Error: Failed to upload file to WhatsApp."
    
    send_whatsapp_document_sync(recipient_id, media_id, os.path.basename(file_path), caption)
    return f"Success: File {os.path.basename(file_path)} sent to {recipient_id}."

from .pdf import generate_estimate_pdf
from .pm import initialize_voyage, check_drift_status, compile_sitrep
from .finance import generate_proposal, create_invoice, check_payment_status
from .calendar import check_calendar_availability, book_calendar_event
from .crm import create_task, list_tasks
from .contacts import create_contact, get_contact_by_email
from .catalog import search_catalog

# TOOL MAPPING
AVAILABLE_TOOLS = {
    "calculate_quote": calculate_quote,
    "list_drive_files": list_drive_files,
    "read_sheet_cell": read_sheet_cell,
    "append_sheet_row": append_sheet_row,
    "generate_estimate_pdf": generate_estimate_pdf,
    "send_file_via_whatsapp": send_file_via_whatsapp,
    "initialize_voyage": initialize_voyage,
    "check_drift_status": check_drift_status,
    "compile_sitrep": compile_sitrep,
    "generate_proposal": generate_proposal,
    "create_invoice": create_invoice,
    "check_payment_status": check_payment_status,
    "check_calendar_availability": check_calendar_availability,
    "book_calendar_event": book_calendar_event,
    "create_task": create_task,
    "list_tasks": list_tasks,
    "create_contact": create_contact,
    "get_contact_by_email": get_contact_by_email,
    "search_catalog": search_catalog
}