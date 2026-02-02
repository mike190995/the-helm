import firebase_admin
from firebase_admin import credentials, firestore
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---
# Ensure your downloaded JSON key is in the same folder and named 'service-account.json'
CRED_PATH = 'service-account.json' 

try:
    cred = credentials.Certificate(CRED_PATH)
    # Get database ID from environment
    db_id = os.getenv('FIRESTORE_DATABASE', '(default)')
    
    firebase_admin.initialize_app(cred)
    # Use specified database if provided
    db = firestore.client(database_id=db_id)
    print(f"✅ Connected to Firestore (database: {db_id}) successfully.")
except Exception as e:
    print(f"❌ Error connecting to Firestore: {e}")
    print("Make sure 'service-account.json' is in the folder and you installed 'pip install firebase-admin python-dotenv'")
    exit()

# --- DATA: SERVICES (Source: Table 1) ---
# We convert strings "$3,500.00" to integers 3500 for math logic.
services_data = {
    # Foundation & Strategy
    "FS-01": {
        "name": "Google Workspace Automation Quickstart",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 3500,
        "description": "'Starting from' package. Automate Workspace apps.",
        "unit": "Project"
    },
    "FS-02": {
        "name": "Google Analytics & Dashboard (Compass)",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 3500,
        "description": "'Starting from' package. Data visualization and GA4 setup.",
        "unit": "Project"
    },
    "FS-03-B": {
        "name": "Digital Presence Kickstart (Basic)",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 2000,
        "description": "Tier for clients without a website. 1-year domain & Workspace seat.",
        "unit": "Project"
    },
    "FS-03-A": {
        "name": "SEO/SEM Foundation (Advanced)",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 4000,
        "description": "Tier for clients with an existing website.",
        "unit": "Project"
    },
    "FS-04": {
        "name": "Cloud Security & Governance Audit (Anchor)",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 5000,
        "description": "Audit package. Can also be Phase 1 for a T&M project.",
        "unit": "Project"
    },
    "FS-05": {
        "name": "Brand Identity Starter Package",
        "category": "Foundation & Strategy",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 6000,
        "description": "'Starting from' package. Managed via Partner Services.",
        "unit": "Project"
    },
    # Application & Development
    "AD-01": {
        "name": "Custom Corporate Software",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 6000,
        "description": "'Starting from' package. Internal tools/Micro-SaaS.",
        "unit": "Project"
    },
    "AD-02": {
        "name": "Generic AI Agent Development",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 7000,
        "description": "'Starting from' package. Chatbots/Assistants.",
        "unit": "Project"
    },
    "AD-03": {
        "name": "Standard Business Website",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 8000,
        "description": "'Starting from' package. Includes first-year subscription fee.",
        "unit": "Project"
    },
    "AD-04": {
        "name": "Native Mobile Application Development",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 10000,
        "description": "'Starting from' package. iOS/Android.",
        "unit": "Project"
    },
    "AD-05": {
        "name": "E-Commerce Platform",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 15000,
        "description": "'Starting from' package. Online store/Shopify alternative.",
        "unit": "Project"
    },
    "AD-06": {
        "name": "Custom AI Agent & Automation Solution",
        "category": "Application & Development",
        "engagement_model": "Fixed-Price",
        "base_price_ttd": 25000,
        "description": "'Starting from' package. For well-defined scopes.",
        "unit": "Project"
    },
    # T&M Rates
    "TM-01": {
        "name": "T&M - Development & Engineering",
        "category": "T&M & Retainer",
        "engagement_model": "Time & Materials",
        "base_price_ttd": 600,
        "description": "Hourly rate for dev/eng hours.",
        "unit": "Hour"
    },
    "TM-02": {
        "name": "T&M - Strategy & Consultation",
        "category": "T&M & Retainer",
        "engagement_model": "Time & Materials",
        "base_price_ttd": 800,
        "description": "Hourly rate for high-level strategy and consultation.",
        "unit": "Hour"
    },
    "RT-01": {
        "name": "Retainer - Dedicated Crew (Tier 1)",
        "category": "T&M & Retainer",
        "engagement_model": "Retainer",
        "base_price_ttd": 3000,
        "description": "5 priority hours, 24/7 monitoring, SLA.",
        "unit": "Month"
    },
    "RT-02": {
        "name": "Retainer - Dedicated Crew (Tier 2)",
        "category": "T&M & Retainer",
        "engagement_model": "Retainer",
        "base_price_ttd": 6000,
        "description": "10 priority hours, 24/7 monitoring, SLA.",
        "unit": "Month"
    }
}

# --- DATA: MODIFIERS (Source: Table 2) ---
modifiers_data = {
    # FS-01 Modifiers
    "M-100": {"name": "Multi-App Integration", "price_ttd": 2000, "service_id": "FS-01", "desc": "Extends automation across multiple apps."},
    "M-101": {"name": "AppSheet UI Layer", "price_ttd": 3000, "service_id": "FS-01", "desc": "Simple AppSheet no-code app."},
    "M-102": {"name": "Advanced Team Training", "price_ttd": 1500, "service_id": "FS-01", "desc": "2-hour training session."},
    
    # FS-02 Modifiers
    "M-110": {"name": "BigQuery Integration", "price_ttd": 4000, "service_id": "FS-02", "desc": "Export raw data to BigQuery."},
    "M-111": {"name": "Advanced E-commerce Tracking", "price_ttd": 3000, "service_id": "FS-02", "desc": "Event tracking for add-to-cart/purchase."},
    "M-112": {"name": "Additional Dashboards", "price_ttd": 1500, "service_id": "FS-02", "desc": "Price per additional custom dashboard."},

    # FS-03-B Modifiers
    "M-115": {"name": "Upgrade: Standard Business Website", "price_ttd": 8000, "service_id": "FS-03-B", "desc": "Upsell to AD-03."},
    "M-116": {"name": "Add: Additional Workspace Seats", "price_ttd": 1600, "service_id": "FS-03-B", "desc": "Price per additional seat."},
    "M-117": {"name": "Add: Brand Identity Starter", "price_ttd": 6000, "service_id": "FS-03-B", "desc": "Upsell to FS-05."},

    # FS-03-A Modifiers
    "M-120": {"name": "Content Strategy & Kickstart", "price_ttd": 3500, "service_id": "FS-03-A", "desc": "Strategy + 5 posts."},
    "M-121": {"name": "Local SEO & GMB Opt.", "price_ttd": 1500, "service_id": "FS-03-A", "desc": "Google Business Profile optimization."},
    "M-122": {"name": "3-Month SEM Management", "price_ttd": 4500, "service_id": "FS-03-A", "desc": "Management only (ad spend excluded)."},

    # FS-04 Modifiers
    "M-130": {"name": "Foundational Implementation", "price_ttd": 4000, "service_id": "FS-04", "desc": "Fix top 10 critical issues."},
    "M-131": {"name": "Security Command Center Setup", "price_ttd": 3500, "service_id": "FS-04", "desc": "Deploy SCC for active monitoring."},
    "M-132": {"name": "Security Protocol Training", "price_ttd": 2000, "service_id": "FS-04", "desc": "Staff training on security."},

    # FS-05 Modifiers
    "M-140": {"name": "Extended Brand Guidelines", "price_ttd": 3000, "service_id": "FS-05", "desc": "Social templates, email signatures."},
    "M-141": {"name": "Physical Asset Design", "price_ttd": 1500, "service_id": "FS-05", "desc": "Business cards, letterhead."},
    "M-142": {"name": "Messaging & Copy Strategy", "price_ttd": 2500, "service_id": "FS-05", "desc": "Define brand voice/tone."},

    # AD-01 Modifiers
    "M-150": {"name": "Google Workspace Integration", "price_ttd": 2500, "service_id": "AD-01", "desc": "Auth with Google/Export to Drive."},
    "M-04":  {"name": "Native Mobile App (Companion)", "price_ttd": 10000, "service_id": "AD-01", "desc": "Companion mobile app."},
    "M-151": {"name": "Advanced Admin Dashboard", "price_ttd": 4000, "service_id": "AD-01", "desc": "User management panel."},
    "M-152": {"name": "3rd Party API Integration", "price_ttd": 2500, "service_id": "AD-01", "desc": "Price per integration (Stripe, etc)."},

    # AD-02 Modifiers
    "M-05":  {"name": "Custom Knowledge Base", "price_ttd": 5000, "service_id": "AD-02", "desc": "Train on private docs."},
    "M-160": {"name": "Multi-language Support", "price_ttd": 3000, "service_id": "AD-02", "desc": "Price per additional language."},
    "M-161": {"name": "CRM / Database Integration", "price_ttd": 4500, "service_id": "AD-02", "desc": "Fetch/write data to DB."},

    # AD-03 Modifiers
    "M-01":  {"name": "E-Commerce Platform", "price_ttd": 7000, "service_id": "AD-03", "desc": "Full e-commerce add-on."},
    "M-02":  {"name": "SEO/SEM Foundation (Advanced)", "price_ttd": 4000, "service_id": "AD-03", "desc": "Add Advanced SEO package."},
    "M-03":  {"name": "Brand Identity Starter", "price_ttd": 6000, "service_id": "AD-03", "desc": "Add Brand Identity package."},
    "M-170": {"name": "Blog / News Module", "price_ttd": 2500, "service_id": "AD-03", "desc": "CMS for news/articles."},
    "M-171": {"name": "Professional Copywriting", "price_ttd": 2000, "service_id": "AD-03", "desc": "Copy for 5 main pages."},

    # AD-04 Modifiers
    "M-180": {"name": "Dual-Platform (iOS & Android)", "price_ttd": 8000, "service_id": "AD-04", "desc": "Deploy to both stores."},
    "M-181": {"name": "Backend Admin Panel", "price_ttd": 6000, "service_id": "AD-04", "desc": "Web portal for app content."},
    "M-182": {"name": "Push Notification Setup", "price_ttd": 2000, "service_id": "AD-04", "desc": "Firebase Cloud Messaging."},
    "M-183": {"name": "In-App Purchase / Payments", "price_ttd": 4000, "service_id": "AD-04", "desc": "Stripe or IAP integration."},

    # AD-05 Modifiers
    "M-190": {"name": "ERP / Inventory Integration", "price_ttd": 7000, "service_id": "AD-05", "desc": "Sync with external software."},
    "M-191": {"name": "Customer Loyalty Program", "price_ttd": 5000, "service_id": "AD-05", "desc": "Points/Rewards system."},
    "M-192": {"name": "Internationalization", "price_ttd": 4000, "service_id": "AD-05", "desc": "Multi-currency/language."},

    # AD-06 Modifiers
    "M-06":  {"name": "IoT Integration (Pub/Sub)", "price_ttd": 10000, "service_id": "AD-06", "desc": "Connect to sensor streams."},
    "M-200": {"name": "Advanced Analytics Dashboard", "price_ttd": 5000, "service_id": "AD-06", "desc": "Monitor AI performance."},
    "M-201": {"name": "Custom Model Training", "price_ttd": 15000, "service_id": "AD-06", "desc": "Vertex AI bespoke model."},
    "M-202": {"name": "Human-in-the-Loop Interface", "price_ttd": 7500, "service_id": "AD-06", "desc": "Approval UI for humans."}
}

# --- UPLOAD LOGIC ---
def hydrate_db():
    print("🚀 Starting Database Hydration for 'The Helm'...")
    
    # Batch writes are more efficient
    batch = db.batch()
    
    # 1. Upload Services
    print("... Queueing Services")
    service_col = db.collection('system_catalog').document('services').collection('items')
    
    for code, data in services_data.items():
        doc_ref = service_col.document(code)
        batch.set(doc_ref, data)

    # 2. Upload Modifiers
    print("... Queueing Modifiers")
    mod_col = db.collection('system_catalog').document('modifiers').collection('items')
    
    for code, data in modifiers_data.items():
        doc_ref = mod_col.document(code)
        batch.set(doc_ref, data)

    # 3. Commit
    print("... Committing to Firestore")
    batch.commit()
    print("✅ Success! 'system_catalog' is now live with Price Book V1.0")

if __name__ == "__main__":
    hydrate_db()