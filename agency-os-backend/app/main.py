import os
import logging
from fastapi import FastAPI, Request, HTTPException, Query, BackgroundTasks
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

# --- LOAD ENV VARS FIRST ---
load_dotenv()

# IMPORTS
# 1. The Voice (Send to WhatsApp)
from .services.whatsapp import send_whatsapp_message, download_whatsapp_media, get_whatsapp_media_url
from vertexai.generative_models import Part
# 2. Agent Team
from .agents.bosun import BosunAgent
from .agents.lookout import LookoutAgent
from .agents.navigator import NavigatorAgent
from .agents.quartermaster import QuartermasterAgent
# 3. The Memory (Firestore)
from .services.state import get_firestore_history, save_conversation_turn, is_message_processed, mark_message_processed

# Initialize Agents
bosun = BosunAgent()
lookout = LookoutAgent()
navigator = NavigatorAgent()
quartermaster = QuartermasterAgent()

# Initialize FastAPI
app = FastAPI()

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from .services.secrets import get_secret

# CONFIGURATION
VERIFY_TOKEN = get_secret("WEBHOOK_VERIFY_TOKEN") or "black_mystic_treefrog_2025"

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "online", "message": "The Helm is active."}

@app.get("/webhook")
async def verify_webhook(
    mode: str = Query(alias="hub.mode"),
    token: str = Query(alias="hub.verify_token"),
    challenge: str = Query(alias="hub.challenge")
):
    """
    Meta Webhook Verification.
    """
    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            logger.info("Webhook verified successfully!")
            return PlainTextResponse(content=challenge, status_code=200)
        else:
            raise HTTPException(status_code=403, detail="Verification failed")
    
    raise HTTPException(status_code=400, detail="Missing parameters")

async def process_user_message(sender_id: str, message_id: str, input_parts: list, user_text: str):
    """
    Background worker to handle agent logic and WhatsApp reply.
    """
    try:
        # --- MEMORY LAYER ---
        history = get_firestore_history(sender_id)
        logger.info(f"📜 Loaded {len(history)} past messages for context.")

        # --- AGENT ORCHESTRATION LAYER ---
        # 1. Ask The Bosun (Supervisor)
        logger.info("⚓ Bosun is reviewing...")
        bosun_reply = await bosun.run(input_parts, history)
        
        final_reply = bosun_reply

        # 2. Check for Routing
        if "[ROUTING: LOOKOUT]" in bosun_reply:
            logger.info("🔭 Routing to The Lookout...")
            final_reply = await lookout.run(input_parts, history)
        elif "[ROUTING: NAVIGATOR]" in bosun_reply:
            logger.info("🧭 Routing to The Navigator...")
            final_reply = await navigator.run(input_parts, history)
        elif "[ROUTING: QUARTERMASTER]" in bosun_reply:
            logger.info("💰 Routing to The Quartermaster...")
            final_reply = await quartermaster.run(input_parts, history)
        
        logger.info(f"🤖 FINAL REPLY: {final_reply}")
        
        # 3. Save the new Turn (User + AI) to Firestore
        save_conversation_turn(sender_id, user_text, final_reply)
        
        # 4. Mark as processed
        mark_message_processed(message_id)

        # --- ACTION LAYER ---
        await send_whatsapp_message(sender_id, final_reply)

    except Exception as e:
        logger.error(f"❌ Error in background process: {e}")

@app.post("/webhook")
async def receive_message(request: Request, background_tasks: BackgroundTasks):
    """
    Receive incoming messages -> Verify Idempotency -> Schedule Background Task -> 200 OK.
    """
    body = await request.json()
    
    try:
        entry = body.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if messages:
            message = messages[0]
            message_id = message.get("id")
            sender_id = message.get("from")
            msg_type = message.get("type")
            
            # --- IDEMPOTENCY CHECK ---
            if is_message_processed(message_id):
                logger.info(f"♻️ DUPLICATE MESSAGE: {message_id} from {sender_id}. Ignoring.")
                return {"status": "ignored"}

            input_parts = []
            user_text = ""

            # 1. Handle Text
            if msg_type == "text":
                user_text = message.get("text", {}).get("body")
                input_parts.append(user_text)
            
            # 2. Handle Media (Image, Video, Audio/Voice)
            elif msg_type in ["image", "video", "audio", "voice"]:
                media_info = message.get(msg_type)
                media_id = media_info.get("id")
                mime_type = media_info.get("mime_type")
                caption = media_info.get("caption", "")
                
                if caption:
                    user_text = caption
                    input_parts.append(caption)
                
                logger.info(f"📥 RECEIVED {msg_type} from {sender_id} (ID: {media_id})")
                
                # Fetch and Download
                media_url = await get_whatsapp_media_url(media_id)
                if media_url:
                    media_bytes = await download_whatsapp_media(media_url)
                    if media_bytes:
                        input_parts.append(Part.from_data(data=media_bytes, mime_type=mime_type))
                        if not user_text:
                            user_text = f"[Sent a {msg_type}]"
            
            if input_parts:
                logger.info(f"📩 Scheduling {msg_type} from {sender_id}")
                
                # Prepend context for agents to see the User ID (useful for file sending)
                context_instruction = f"[CONTEXT: USER_ID={sender_id}]"
                input_parts.insert(0, context_instruction)

                # TRIGGER BACKGROUND TASK
                background_tasks.add_task(process_user_message, sender_id, message_id, input_parts, user_text)

    except Exception as e:
        logger.error(f"Error parsing webhook: {e}")
        return {"status": "error"}

    return {"status": "accepted"}
