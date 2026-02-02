
import os
from google.cloud import firestore
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")

db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)

def audit_catalog():
    print("--- Auditing Firestore Catalog ---")
    categories = ["services", "modifiers"]
    
    for cat in categories:
        print(f"Category: {cat}")
        items_ref = db.collection('system_catalog').document(cat).collection('items')
        docs = items_ref.stream()
        
        found = False
        for doc in docs:
            found = True
            data = doc.to_dict()
            name = data.get('name', 'N/A')
            price = data.get('base_price_ttd') or data.get('price_ttd') or 0
            desc = data.get('description', 'No description')
            print(f"  - [{doc.id}] {name}: ${price} TTD")
            print(f"    - {desc}")
        
        if not found:
            print("  (No items found in this category)")

if __name__ == "__main__":
    audit_catalog()
