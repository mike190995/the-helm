
import asyncio
import os
from dotenv import load_dotenv

# Load Env FIRST
load_dotenv(override=True)

from app.services.catalog import search_catalog

def test_catalog_service():
    print("🔎 Testing Catalog Search Service...\n")
    
    # 1. Test Known Service
    print("--- 1. Searching for 'Automation' ---")
    result_1 = search_catalog("Automation", "services")
    print(f"Result:\n{result_1}\n")
    
    # 2. Test Known Modifier (Upsell)
    print("--- 2. Searching for 'Priority' (Modifier) ---")
    result_2 = search_catalog("Priority", "modifiers")
    print(f"Result:\n{result_2}\n")
    
    # 3. Test Unknown/Custom
    print("--- 3. Searching for 'Flux Capacitor' (Unknown) ---")
    result_3 = search_catalog("Flux Capacitor", "services")
    print(f"Result:\n{result_3}\n")

if __name__ == "__main__":
    test_catalog_service()
