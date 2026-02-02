import os
import logging
import datetime
from google.cloud import firestore
from vertexai.generative_models import Content, Part

logger = logging.getLogger(__name__)

# Initialize Firestore Client
# It automatically picks up credentials from 'gcloud auth application-default login'
try:
    PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
    # UPDATED: We now check for a specific database ID. 
    # If not found in .env, it defaults to '(default)'
    DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")
    
    db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
    logger.info(f"🔥 Connected to Firestore DB: {DATABASE_ID}")
except Exception as e:
    logger.error(f"🔥 Firestore Init Failed: {e}")
    db = None

def get_firestore_history(session_id: str, limit: int = 10):
    """
    Retrieves the last N messages for a phone number and converts them
    to Vertex AI 'Content' objects for the model.
    """
    if not db:
        return []

    doc_ref = db.collection("conversations").document(session_id)
    
    try:
        doc = doc_ref.get()
        if not doc.exists:
            return []

        data = doc.to_dict()
        # We store messages as a simple list of dicts: [{'role': 'user', 'text': 'hi'}, ...]
        raw_history = data.get("history", [])
        
        # Get only the last N turns to save tokens
        recent_history = raw_history[-limit:]

        # Convert to Vertex AI format
        vertex_history = []
        for msg in recent_history:
            role = msg.get("role")
            text = msg.get("text")
            if role and text:
                # Vertex AI expects 'user' or 'model' roles
                # We map our stored roles to Vertex roles just in case
                v_role = "user" if role == "user" else "model"
                vertex_history.append(
                    Content(role=v_role, parts=[Part.from_text(text)])
                )
        
        return vertex_history

    except Exception as e:
        logger.error(f"❌ Error fetching history: {e}")
        return []


def is_message_processed(message_id: str) -> bool:
    """
    Checks if a message ID has already been processed.
    """
    if not db:
        return False
    
    doc_ref = db.collection("processed_messages").document(message_id)
    try:
        return doc_ref.get().exists
    except Exception as e:
        logger.error(f"❌ Error checking idempotency: {e}")
        return False

def mark_message_processed(message_id: str):
    """
    Records a message ID as processed.
    """
    if not db:
        return

    doc_ref = db.collection("processed_messages").document(message_id)
    try:
        doc_ref.set({
            "processed_at": datetime.datetime.now(datetime.timezone.utc)
        })
    except Exception as e:
        logger.error(f"❌ Error marking message processed: {e}")

def save_conversation_turn(session_id: str, user_text: str, ai_text: str):
    """
    Saves the user's message and the AI's reply to Firestore.
    """
    if not db:
        return

    doc_ref = db.collection("conversations").document(session_id)
    
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    # Create the new message objects
    new_messages = [
        {"role": "user", "text": user_text, "timestamp": timestamp},
        {"role": "model", "text": ai_text, "timestamp": timestamp}
    ]

    try:
        # We use array_union to append to the list
        # set(..., merge=True) ensures we create the doc if it doesn't exist
        doc_ref.set({
            "updated_at": timestamp,
            # Note: In production, array_union is safer, but for simple chatbots, 
            # reading and writing the list or using a subcollection is cleaner.
            # Here we rely on Firestore's array union behavior.
        }, merge=True)
        
        # Append messages
        # Note: 'array_union' only adds UNIQUE elements. Since timestamps differ, they are unique.
        doc_ref.update({
            "history": firestore.ArrayUnion(new_messages)
        })
        
        logger.info(f"💾 Saved turn for {session_id}")

    except Exception as e:
        logger.error(f"❌ Error saving history: {e}")