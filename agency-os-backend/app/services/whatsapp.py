import os
import httpx
import logging
from .secrets import get_secret

# Configure logging
logger = logging.getLogger(__name__)

async def send_whatsapp_message(to: str, body: str):
    token = get_secret("WHATSAPP_TOKEN")
    phone_number_id = get_secret("PHONE_NUMBER_ID")

    if not token or not phone_number_id:
        logger.error("❌ ERROR: WHATSAPP_TOKEN or PHONE_NUMBER_ID is missing (Env or Secret Manager)")
        return

    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": body},
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            logger.info(f"✅ Message sent to {to}!")
        except Exception as e:
            logger.error(f"❌ Failed to send: {e}")

async def get_whatsapp_media_url(media_id: str):
    """
    Fetches the download URL for a given media ID from Meta.
    """
    token = get_secret("WHATSAPP_TOKEN")
    if not token:
        logger.error("❌ WHATSAPP_TOKEN missing")
        return None

    url = f"https://graph.facebook.com/v21.0/{media_id}"
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json().get("url")
        except Exception as e:
            logger.error(f"❌ Failed to get media URL for {media_id}: {e}")
            return None

async def download_whatsapp_media(media_url: str):
    """
    Downloads media bytes from the provided URL.
    """
    token = get_secret("WHATSAPP_TOKEN")
    if not token:
        logger.error("❌ WHATSAPP_TOKEN missing")
        return None

    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        try:
            # Note: Meta media URLs don't always require the header if the URL is signed,
            # but usually, the Authorization header is required.
            response = await client.get(media_url, headers=headers)
            response.raise_for_status()
            return response.content
        except Exception as e:
            logger.error(f"❌ Failed to download media from {media_url}: {e}")
            return None

async def upload_whatsapp_media(file_path: str, mime_type: str):
    """
    Uploads a file to Meta's servers and returns the media ID.
    """
    token = get_secret("WHATSAPP_TOKEN")
    phone_number_id = get_secret("PHONE_NUMBER_ID")
    
    if not token or not phone_number_id:
        logger.error("❌ WHATSAPP_TOKEN or PHONE_NUMBER_ID missing")
        return None

    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/media"
    headers = {"Authorization": f"Bearer {token}"}
    
    if not os.path.exists(file_path):
        logger.error(f"❌ File not found: {file_path}")
        return None

    async with httpx.AsyncClient() as client:
        try:
            with open(file_path, "rb") as f:
                files = {
                    "file": (os.path.basename(file_path), f, mime_type),
                }
                data = {
                    "messaging_product": "whatsapp",
                    "type": mime_type
                }
                response = await client.post(url, headers=headers, files=files, data=data)
                response.raise_for_status()
                return response.json().get("id")
        except Exception as e:
            logger.error(f"❌ Failed to upload media {file_path}: {e}")
            return None

async def send_whatsapp_document(to: str, media_id: str, filename: str, caption: str = None):
    """
    Sends a document to a WhatsApp user using a media ID.
    """
    token = get_secret("WHATSAPP_TOKEN")
    phone_number_id = get_secret("PHONE_NUMBER_ID")

    if not token or not phone_number_id:
        logger.error("❌ WHATSAPP_TOKEN or PHONE_NUMBER_ID missing")
        return

    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "document",
        "document": {
            "id": media_id,
            "filename": filename
        }
    }
    
    if caption:
        payload["document"]["caption"] = caption

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            logger.info(f"✅ Document sent to {to}!")
        except Exception as e:
            logger.error(f"❌ Failed to send document: {e}")

# --- SYNCHRONOUS VERSIONS (FOR TOOLS) ---

def upload_whatsapp_media_sync(file_path: str, mime_type: str):
    """
    Synchronous version of upload_whatsapp_media for use in tools.
    """
    token = get_secret("WHATSAPP_TOKEN")
    phone_number_id = get_secret("PHONE_NUMBER_ID")
    
    if not token or not phone_number_id:
        logger.error("❌ WHATSAPP_TOKEN or PHONE_NUMBER_ID missing")
        return None

    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/media"
    headers = {"Authorization": f"Bearer {token}"}
    
    if not os.path.exists(file_path):
        logger.error(f"❌ File not found: {file_path}")
        return None

    with httpx.Client() as client:
        try:
            with open(file_path, "rb") as f:
                files = {
                    "file": (os.path.basename(file_path), f, mime_type),
                }
                data = {
                    "messaging_product": "whatsapp",
                    "type": mime_type
                }
                response = client.post(url, headers=headers, files=files, data=data)
                response.raise_for_status()
                return response.json().get("id")
        except Exception as e:
            logger.error(f"❌ Failed to upload media {file_path}: {e}")
            return None

def send_whatsapp_document_sync(to: str, media_id: str, filename: str, caption: str = None):
    """
    Synchronous version of send_whatsapp_document for use in tools.
    """
    token = get_secret("WHATSAPP_TOKEN")
    phone_number_id = get_secret("PHONE_NUMBER_ID")

    if not token or not phone_number_id:
        logger.error("❌ WHATSAPP_TOKEN or PHONE_NUMBER_ID missing")
        return

    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "document",
        "document": {
            "id": media_id,
            "filename": filename
        }
    }
    
    if caption:
        payload["document"]["caption"] = caption

    with httpx.Client() as client:
        try:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            logger.info(f"✅ Document sent to {to}!")
        except Exception as e:
            logger.error(f"❌ Failed to send document: {e}")