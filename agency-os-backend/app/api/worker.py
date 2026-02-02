from fastapi import APIRouter, Request, BackgroundTasks
from app.services.firestore import FirestoreService
from app.services.vertex import VertexService
from app.services.whatsapp import WhatsAppService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

async def process_logic(body: dict):
    """
    Core business logic: Load -> Generate -> Send.
    """
    try:
        # Extract message details
        entry = body.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        
        if not messages:
            return

        message = messages[0]
        from_phone = message.get("from")
        text_body = message.get("text", {}).get("body", "")
        
        if not from_phone or not text_body:
            logger.warning("Skipping message with no phone or text")
            return

        logger.info(f"Processing message from {from_phone}: {text_body}")

        # Initialize services
        firestore_service = FirestoreService()
        vertex_service = VertexService()
        whatsapp_service = WhatsAppService()

        # 1. State: Save User Message
        await firestore_service.add_user_message(from_phone, text_body)

        # 2. State: Load History
        history = await firestore_service.get_chat_history(from_phone)

        # 3. Brain: Generate Reply
        reply_text = await vertex_service.generate_reply(history)
        logger.info(f"Generated reply: {reply_text}")

        # 4. Ingress (Outbound): Send Reply
        sent = await whatsapp_service.send_message(from_phone, reply_text)
        
        # 5. State: Save AI Message
        if sent:
            await firestore_service.add_ai_message(from_phone, reply_text)
        else:
            logger.error("Failed to send WhatsApp message")

    except Exception as e:
        logger.error(f"Error in process_logic: {e}", exc_info=True)


@router.post("/process")
async def process_message_endpoint(request: Request, background_tasks: BackgroundTasks):
    """
    Triggered by Cloud Tasks.
    """
    body = await request.json()
    logger.info("Worker received task")
    
    # Run in background even though Cloud Tasks is async? 
    # Yes, ensure we return 200 fast to Cloud Tasks so it marks as done.
    # Although Cloud Tasks waits for response code.
    # If we want to retry on failure, we should await here.
    # If we want to retry, we MUST await. Cloud Tasks retries on non-2xx.
    
    await process_logic(body)
    
    return {"status": "processed"}
