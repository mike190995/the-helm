
import os
from google.cloud import firestore
from datetime import datetime, timedelta
from dotenv import load_dotenv

# ==========================================
# SETUP
# ==========================================
load_dotenv() # Load .env file

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "senmizu")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")

db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)

print("📋 Initializing The Job Queue (Tasks)...")

# ==========================================
# 1. CX TASK: The Proposal Nudge
# Owner: The Lookout
# Logic: "Proposal sent 48 hours ago. No reply."
# ==========================================
task_cx_id = "TSK-CX-001"
task_cx_data = {
    "task_id": task_cx_id,
    "created_at": datetime.now(),
    "due_at": datetime.now() + timedelta(hours=4), # Due today
    
    # ROUTING
    "category": "CX",
    "agent_owner": "The Lookout",
    "status": "Pending",
    "priority": "Normal",

    # CONTEXT
    "related_client_ref": "/crm-clients/18683463916",
    "related_doc_ref": "/finance_records/PROP-TEST-SCRIPT-001",

    # JOB SPEC
    "action_type": "send_proposal_followup",
    "description": "Proposal PROP-001 sent > 48h ago. No client response. Send gentle WhatsApp nudge.",
    
    # PAYLOAD (What the agent needs to do the job)
    "payload": {
        "client_name": "John Doe",
        "proposal_url": "https://drive.google.com/file/d/sample-proposal",
        "last_interaction": "2 days ago"
    },

    "human_required": False # Agent can handle this autonomously
}

db.collection('tasks').document(task_cx_id).set(task_cx_data)
print(f"🔭 Added Task: {task_cx_id} (Lookout Nudge)")


# ==========================================
# 2. PM TASK: The Drift Warning
# Owner: The Navigator
# Logic: "Project silent for > 72h. Check in."
# ==========================================
task_pm_id = "TSK-PM-002"
task_pm_data = {
    "task_id": task_pm_id,
    "created_at": datetime.now(),
    "due_at": datetime.now(), # Due immediately
    
    # ROUTING
    "category": "PM",
    "agent_owner": "The Navigator",
    "status": "Pending",
    "priority": "High",

    # CONTEXT
    "related_client_ref": "/crm-clients/18683463916",
    "related_doc_ref": "/pm_projects/VYG-GALLEON-002", # Linking to the complex project

    # JOB SPEC
    "action_type": "resolve_drift",
    "description": "Drift Alert: 'Apex Enterprise AI Core' has no updates for 96 hours.",
    
    # PAYLOAD
    "payload": {
        "days_since_update": 4,
        "health_status": "Yellow"
    },

    # This requires YOU (The Captain) to verify before sending anything
    "human_required": True 
}

db.collection('tasks').document(task_pm_id).set(task_pm_data)
print(f"🧭 Added Task: {task_pm_id} (Navigator Drift Alert)")


# ==========================================
# 3. CRITICAL TASK: The Blocker
# Owner: The Navigator / The Bosun
# Logic: "We are blocked by the client."
# ==========================================
task_blocker_id = "TSK-CRIT-003"
task_blocker_data = {
    "task_id": task_blocker_id,
    "created_at": datetime.now(),
    "due_at": datetime.now(),
    
    # ROUTING
    "category": "PM",
    "agent_owner": "The Navigator",
    "status": "Flagged", # Already flagged as an issue
    "priority": "Critical",

    # CONTEXT
    "related_client_ref": "/crm-clients/18683463916",
    "related_doc_ref": "/pm_projects/VYG-GALLEON-002",

    # JOB SPEC
    "action_type": "escalate_blocker",
    "description": "BLOCKER: Missing API Keys. Development halted.",
    
    # PAYLOAD
    "payload": {
        "blocker_detail": "Waiting for Client IT Dept.",
        "impact": "Milestone delayed by 2 days."
    },

    "human_required": True 
}

db.collection('tasks').document(task_blocker_id).set(task_blocker_data)
print(f"🔴 Added Task: {task_blocker_id} (Critical Blocker)")

print("\n✅ Job Queue Seeded. The Helm is now tracking work.")