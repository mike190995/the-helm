
import logging
import os
from google.cloud import firestore

logger = logging.getLogger(__name__)

# Initialize Firestore
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")

try:
    db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
except Exception as e:
    logger.warning(f"Catalog Service Firestore Init Failed: {e}")
    db = None

def search_catalog(query: str, category: str = "services") -> str:
    """
    Scans the Firestore system_catalog for items matching the query.
    Includes intelligent cross-sell suggestions.
    """
    if not db:
        return "System error: Firestore not connected."

    try:
        query_lower = query.lower()
        collection_ref = db.collection('system_catalog').document(category).collection('items')
        docs = collection_ref.stream()
        
        matches = []
        for doc in docs:
            data = doc.to_dict()
            name = data.get('name', '').lower()
            description = data.get('description', '').lower()
            
            if query_lower in name or query_lower in description:
                price = data.get('base_price_ttd') or data.get('price_ttd') or 0
                matches.append(f"- **{data.get('name')}**: ${price:,.2f} TTD\n  _{data.get('description')}_")

        if not matches:
            return f"No {category} found matching '{query}'. Try broader terms."

        response = f"Found {len(matches)} matching {category}:\n" + "\n".join(matches)

        # Cross-sell logic
        cross_sells = []
        if category == "services":
            cross_sell_ref = db.collection('system_catalog').document('modifiers').collection('items')
            
            if "website" in query_lower or "web design" in query_lower:
                # Suggest SEO and Branding
                cs_docs = cross_sell_ref.where('name', 'in', ['SEO/SEM Foundation', 'Brand Identity Starter']).stream()
                for d in cs_docs:
                    data = d.to_dict()
                    cross_sells.append(f"- **{data.get('name')}**: Add for ${data.get('price_ttd', 0):,.2f} TTD")
            
            if "agent" in query_lower or "automation" in query_lower or "ai" in query_lower:
                # Suggest Integration
                cs_docs = cross_sell_ref.where('name', '==', 'Multi-App Integration').stream()
                for d in cs_docs:
                    data = d.to_dict()
                    cross_sells.append(f"- **{data.get('name')}**: Add for ${data.get('price_ttd', 0):,.2f} TTD")

        if cross_sells:
            response += "\n\nRecommended Add-ons:\n" + "\n".join(cross_sells)
            response += "\n\n*Tip: Ask for 'The Admiral's Package' to bundle and save 15%!*"

        return response

    except Exception as e:
        logger.error(f"Error searching catalog: {e}")
        return f"Error searching catalog: {e}"
