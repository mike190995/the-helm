
import os
import uuid
import datetime
import logging
from google.cloud import firestore

logger = logging.getLogger(__name__)

# Initialize Firestore
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")

try:
    db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
except Exception as e:
    logger.warning(f"⚠️ CRM Service Firestore Init Failed: {e}")
    db = None

def create_task(description: str, due_date: str, priority: str = "Medium") -> str:
    """
    Creates an internal task for the Admin ("The Admiral").
    
    Args:
        description: What needs to be done.
        due_date: Natural language string (e.g. "Next Wednesday", "Tomorrow") to be stored as text for now, 
                  or parsed if we add a parser later.
        priority: High, Medium, Low.
    """
    if not db:
        return "System error: Firestore not connected."

    task_id = f"TASK-{uuid.uuid4().hex[:6].upper()}"
    created_at = datetime.datetime.now(datetime.timezone.utc)
    
    task_data = {
        "task_id": task_id,
        "description": description,
        "due_date": due_date,
        "priority": priority,
        "status": "Pending",
        "created_at": created_at
    }
    
    try:
        db.collection("crm_tasks").document(task_id).set(task_data)
        logger.info(f"📝 Created CRM Task {task_id}: {description}")
        return f"Task Created! [{priority}] {description} (Due: {due_date})"
    except Exception as e:
        logger.error(f"❌ Error creating task: {e}")
        return f"Error creating task: {e}"

def list_tasks(status: str = "Pending") -> str:
    """
    Lists tasks by status.
    """
    if not db:
        return "System error: Firestore not connected."

    try:
        tasks = db.collection("crm_tasks").where("status", "==", status).stream()
        task_list = []
        
        for task in tasks:
            d = task.to_dict()
            task_list.append(f"- [{d.get('priority')}] {d.get('description')} (Due: {d.get('due_date')})")
            
        if not task_list:
            return f"No {status} tasks found."
            
        return f"📋 **{status} Tasks:**\n" + "\n".join(task_list)
    except Exception as e:
        logger.error(f"❌ Error listing tasks: {e}")
        return f"Error listing tasks: {e}"
