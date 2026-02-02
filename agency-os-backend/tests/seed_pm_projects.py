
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

print("🧭 Initializing The Navigator's Chart (PM Projects)...")

# ==========================================
# 1. THE SPEEDBOAT (Simple Project)
# Service: FS-01 (Workspace Automation)
# Logic: Simple milestones, short timeline.
# ==========================================
speedboat_id = "VYG-SPEEDBOAT-001"
speedboat_data = {
    "voyage_id": speedboat_id,
    "project_name": "Rapid Workspace Setup",
    # Linking to the client phone number from your screenshot
    "client_ref": "/crm-clients/18683463916", 
    "service_type": "FS-01",
    
    # HEALTH: Green (On Track)
    "status": "In Progress",
    "health": "Green", 
    "last_updated": datetime.now(),
    
    # TIMELINE
    "start_date": datetime.now() - timedelta(days=2),
    "projected_end_date": datetime.now() + timedelta(days=5),

    # MILESTONE: Single Phase
    "current_milestone": {
        "name": "DNS Verification & User Import",
        "due_date": datetime.now() + timedelta(days=1),
        "status": "In Progress"
    },

    # RESOURCES: Minimal
    "resources": {
        "drive_folder": "https://drive.google.com/drive/folders/SAMPLE-SPEEDBOAT"
    }
}

# Write to DB
db.collection('pm_projects').document(speedboat_id).set(speedboat_data)
print(f"✅ Launched Speedboat: {speedboat_id}")


# ==========================================
# 2. THE GALLEON (Complex Project)
# Service: AD-06 (Custom AI) + M-201 (Custom Model)
# Logic: Complex phases, blockers, and deep tech stack.
# ==========================================
galleon_id = "VYG-GALLEON-002"
galleon_data = {
    "voyage_id": galleon_id,
    "project_name": "Apex Enterprise AI Core",
    "client_ref": "/crm-clients/18683463916",
    "service_type": "AD-06",
    "modifiers": ["M-201", "M-200"], # Custom Model + Dashboard [cite: 37]
    
    # HEALTH: Yellow (Drifting/Risk)
    "status": "Development - Phase 2",
    "health": "Yellow", 
    
    # DRIFT LOGIC: Last updated 4 days ago (> 72h trigger)
    "last_updated": datetime.now() - timedelta(days=4), 
    
    # TIMELINE
    "start_date": datetime.now() - timedelta(days=30),
    "projected_end_date": datetime.now() + timedelta(days=60),

    # MILESTONE: Granular
    "current_milestone": {
        "name": "Vertex AI Vector Search Implementation",
        "due_date": datetime.now() + timedelta(days=5),
        "status": "Blocked",
        "completion_percentage": 45
    },

    # BLOCKERS: Populated (Navigator watches this array)
    "blockers": [
        "Waiting for API Access Key from Client IT Dept"
    ],

    # RESOURCES: Full Tech Stack
    "resources": {
        "drive_folder": "https://drive.google.com/drive/folders/SAMPLE-GALLEON",
        "github_repo": "https://github.com/senmizu/apex-ai-core",
        "kanban_board": "https://jira.com/projects/APEX",
        "staging_url": "https://staging.senmizu.com/apex-v1"
    }
}

# Write to DB
db.collection('pm_projects').document(galleon_id).set(galleon_data)
print(f"⚠️ Launched Galleon (Drifting): {galleon_id}")

print("\n🚀 Database Seed Complete. The Navigator is ready.")