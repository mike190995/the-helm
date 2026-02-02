import os
import logging
import datetime
from google.cloud import firestore
from .google_utils import get_workspace_service

logger = logging.getLogger(__name__)

# Initialize Firestore
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")

try:
    db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
except Exception as e:
    logger.warning(f"CRM Service Firestore Init Failed: {e}")
    db = None

def create_contact(first_name: str, last_name: str, email: str, phone: str = None, company: str = None, notes: str = None) -> str:
    """
    Creates a new contact in Google Contacts (People API).
    """
    # 1. Save to Firestore (Redundancy)
    firestore_success = False
    if db:
        try:
            contact_id = email.lower() # Use email as unique ID
            now = datetime.datetime.now(datetime.timezone.utc)
            contact_data = {
                "first_name": first_name,
                "last_name": last_name,
                "email": email.lower(),
                "phone": phone,
                "company": company,
                "notes": notes,
                "created_at": now,
                "updated_at": now,
                "source": "The Helm Agent"
            }
            db.collection("crm_contacts").document(contact_id).set(contact_data, merge=True)
            logger.info(f"Firestore contact saved: {contact_id}")
            firestore_success = True
        except Exception as fe:
            logger.error(f"Firestore Save Error: {fe}")

    # 2. Save to Google Contacts
    google_success = False
    try:
        # Authenticate
        scopes = ['https://www.googleapis.com/auth/contacts']
        service = get_workspace_service('people', 'v1', scopes)
        
        if not service:
             logger.warning("Could not connect to Google Contacts.")
        else:
            # Construct JSON body for Person resource
            person_body = {
                "names": [{"givenName": first_name, "familyName": last_name}],
                "emailAddresses": [{"value": email, "type": "work"}]
            }
            
            if phone:
                person_body["phoneNumbers"] = [{"value": phone, "type": "mobile"}]
            if company:
                 person_body["organizations"] = [{"name": company, "title": "Client", "type": "work"}]
            if notes:
                person_body["biographies"] = [{"value": notes, "contentType": "TEXT_PLAIN"}]

            service.people().createContact(body=person_body).execute()
            logger.info(f"Google Contact created: {first_name} {last_name}")
            google_success = True

    except Exception as ge:
        logger.error(f"Google Contacts Error: {ge}")

    if firestore_success and google_success:
        return f"Successfully created contact '{first_name} {last_name}' in both CRM (Firestore) and Google Contacts."
    elif firestore_success:
        return f"Contact '{first_name} {last_name}' saved to local CRM (Firestore), but Google Contacts sync failed."
    elif google_success:
        return f"Contact '{first_name} {last_name}' saved to Google Contacts, but local CRM (Firestore) failed."
    else:
        return f"System error: Failed to save contact to any database."

def get_contact_by_email(email: str) -> str:
    """
    Searches for a contact by email.
    """
    try:
        scopes = ['https://www.googleapis.com/auth/contacts.readonly']
        service = get_workspace_service('people', 'v1', scopes)
        if not service:
             return "System error: Could not connect to Google Contacts."

        # searchContacts is the endpoint for finding people
        # query specifies what to search for
        # readMask specifies fields to return
        results = service.people().searchContacts(
            query=email,
            readMask="names,emailAddresses,organizations"
        ).execute()
        
        if 'results' in results:
            for item in results['results']:
                person = item['person']
                names = person.get('names', [])
                name_str = f"{names[0].get('givenName', '')} {names[0].get('familyName', '')}" if names else "Unknown"
                return f"Found contact: {name_str} ({email})"
                
        return f"No contact found with email {email}."

    except Exception as e:
        logger.error(f"❌ Error searching contact: {e}")
        return f"Error searching contact: {e}"
