from fastapi import APIRouter, Request, Response, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
from app.config import settings
from app.services.queue import QueueService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/")
async def verify_webhook(request: Request):
    """
    Handle the WhatsApp Verification Challenge.
    """
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == settings.WEBHOOK_VERIFY_TOKEN:
            logger.info("WEBHOOK_VERIFIED")
            return int(challenge)
        else:
            raise HTTPException(status_code=403, detail="Forbidden")
    
    raise HTTPException(status_code=400, detail="Bad Request")

@router.post("/")
async def receive_message(request: Request):
    """
    Receive incoming messages and push to queue.
    Returns 200 OK immediately.
    """
    try:
        body = await request.json()
        logger.info(f"Received webhook payload: {body}")
        
        # Check if it's a message (not a status update)
        entry = body.get("entry", [])
        if entry:
            changes = entry[0].get("changes", [])
            if changes:
                value = changes[0].get("value", {})
                if "messages" in value:
                    # It's a message, enqueue it
                    queue_service = QueueService()
                    await queue_service.enqueue_message(body)
                    logger.info("Enqueued message for processing")

        return JSONResponse(content={"status": "received"})
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        # Always return 200 to Meta, even if we error, to prevent retries of bad payloads
        return JSONResponse(content={"status": "error", "message": str(e)})
