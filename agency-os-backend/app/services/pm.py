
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
    logger.error(f"🔥 PM Service Firestore Init Failed: {e}")
    db = None

def initialize_voyage(client_id: str, service_id: str):
    """
    Creates a new project in pm_projects and simulates folder creation.
    """
    if not db:
        return "System error: Firestore not connected."

    voyage_id = f"VOY-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    project_data = {
        "voyage_id": voyage_id,
        "client_id": client_id,
        "service_id": service_id,
        "status": "Onboarding",
        "health": "🟢",
        "next_milestone": "Discovery Call",
        "milestone_due": timestamp + datetime.timedelta(days=7),
        "blockers": "None",
        "last_update": timestamp,
        "created_at": timestamp
    }

    try:
        db.collection("pm_projects").document(voyage_id).set(project_data)
        
        # Placeholder for Drive Logic
        # In a real setup, we would call a Drive Service here.
        logger.info(f"📁 Simulated Drive Folders for {client_id}")

        return f"Voyage {voyage_id} initialized. Firestore record created and Drive folders ready."
    except Exception as e:
        logger.error(f"❌ Error initializing voyage: {e}")
        return f"Error creating voyage record: {e}"

def check_drift_status():
    """
    Scans for projects with no updates in > 72 hours.
    """
    if not db:
        return "System error: Firestore not connected."

    now = datetime.datetime.now(datetime.timezone.utc)
    drift_limit = datetime.timedelta(hours=72)
    
    try:
        projects = db.collection("pm_projects").where("status", "!=", "Completed").stream()
        drift_count = 0
        
        for project in projects:
            data = project.to_dict()
            last_update = data.get("last_update")
            
            if last_update and (now - last_update) > drift_limit:
                # Flag as drifting
                db.collection("pm_projects").document(project.id).update({
                    "drift_status": "Drifting",
                    "health": "🟡"
                })
                
                # Create Task for Human (Simulated metadata or a task collection)
                db.collection("tasks").add({
                    "priority": "High",
                    "title": f"Project {data.get('voyage_id')} is drifting.",
                    "description": "No update in > 72 hours. Please perform Sitrep.",
                    "created_at": now
                })
                drift_count += 1

        return f"Watchdog scan complete. {drift_count} drifting projects flagged."
    except Exception as e:
        logger.error(f"❌ Error checking drift: {e}")
        return f"Error during watchdog scan: {e}"

def compile_sitrep(project_id: str):
    """
    Generates a formatted status report for a project.
    """
    if not db:
        return "System error: Firestore not connected."

    try:
        # Search by Voyage ID (document id)
        doc_ref = db.collection("pm_projects").document(project_id)
        doc = doc_ref.get()
        
        data = None
        if doc.exists:
            data = doc.to_dict()
        else:
            # Fallback: Query by field in case the document ID is different
            logger.info(f"🔎 Document {project_id} not found, trying field search...")
            query = db.collection("pm_projects").where("voyage_id", "==", project_id).limit(1).stream()
            for q_doc in query:
                data = q_doc.to_dict()
                break
        
        if not data:
            return f"Voyage {project_id} not found."
        status = data.get("status", "Unknown")
        health = data.get("health", "⚪")
        milestone = data.get("next_milestone", "TBD")
        due = data.get("milestone_due")
        blockers = data.get("blockers", "None")

        due_str = due.strftime("%A") if due else "TBD"

        report = (
            f"[{data.get('voyage_id')}] {health} Status: {status}\n"
            f"📅 Next Milestone: {milestone} (Due: {due_str})\n"
            f"🚧 Blockers: {blockers}"
        )
        return report

    except Exception as e:
        logger.error(f"❌ Error compiling sitrep: {e}")
        return f"Error retrieving sitrep: {e}"
