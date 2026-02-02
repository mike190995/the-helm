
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
    logger.error(f"🔥 Finance Service Firestore Init Failed: {e}")
    db = None

def generate_proposal(client_id: str, service_details: str, amount: float):
    """
    Drafts a proposal and stores a record in Firestore.
    """
    if not db:
        return "System error: Firestore not connected."

    proposal_id = f"PROP-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    proposal_data = {
        "proposal_id": proposal_id,
        "client_id": client_id,
        "service_details": service_details,
        "amount": amount,
        "currency": "TTD",
        "status": "Draft",
        "created_at": timestamp
    }

    try:
        db.collection("finance_proposals").document(proposal_id).set(proposal_data)
        logger.info(f"📄 Proposal {proposal_id} drafted for {client_id}")
        return f"Proposal {proposal_id} for {service_details} drafted. Total: ${amount:,.2f} TTD. Status: Draft."
    except Exception as e:
        logger.error(f"❌ Error drafting proposal: {e}")
        return f"Error drafting proposal: {e}"

def create_invoice(client_id: str, amount: float, description: str = "Agency Services"):
    """
    Generates an invoice record in Firestore.
    """
    if not db:
        return "System error: Firestore not connected."

    invoice_id = f"INV-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    invoice_data = {
        "invoice_id": invoice_id,
        "client_id": client_id,
        "description": description,
        "amount": amount,
        "currency": "TTD",
        "status": "Unpaid",
        "issued_at": timestamp,
        "due_date": timestamp + datetime.timedelta(days=14)
    }

    try:
        db.collection("finance_records").document(invoice_id).set(invoice_data)
        logger.info(f"💰 Invoice {invoice_id} created for {client_id}")
        return f"Invoice {invoice_id} created for {description}. Total: ${amount:,.2f} TTD. Due: {invoice_data['due_date'].strftime('%Y-%m-%d')}."
    except Exception as e:
        logger.error(f"❌ Error creating invoice: {e}")
        return f"Error creating invoice: {e}"

def check_payment_status(invoice_id: str):
    """
    Checks the status of a specific invoice.
    """
    if not db:
        return "System error: Firestore not connected."

    try:
        doc = db.collection("finance_records").document(invoice_id).get()
        if not doc.exists:
            return f"Invoice {invoice_id} not found."

        data = doc.to_dict()
        status = data.get("status", "Unknown")
        amount = data.get("amount", 0)
        
        status_emoji = "✅" if status == "Paid" else "⏳"
        return f"Invoice {invoice_id} Status: {status} {status_emoji}. Amount: ${amount:,.2f} TTD."
    except Exception as e:
        logger.error(f"❌ Error checking payment: {e}")
        return f"Error checking payment: {e}"
