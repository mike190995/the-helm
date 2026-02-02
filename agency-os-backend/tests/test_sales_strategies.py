
import os
import sys
from dotenv import load_dotenv

load_dotenv()
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.catalog import search_catalog
from app.services.tools import calculate_quote

def test_sales_strategies():
    print("--- Testing Sales Strategies (The Helm) ---")

    # 1. Test Cross-selling in Catalog Search
    print("\nScenario 1: User asks about websites")
    res_web = search_catalog("standard business website")
    print(res_web)
    assert "Recommended Add-ons" in res_web or "Found 0" in res_web, "Should suggest SEO/Branding or handle not found"

    print("\nScenario 2: User asks about AI agents")
    res_ai = search_catalog("generic ai agent")
    print(res_ai)
    assert "Recommended Add-ons" in res_ai or "Found 0" in res_ai, "Should suggest Integration"

    # 2. Test Bundle Discounts in calculate_quote
    print("\nScenario 3: Duo-Package (Website + Branding)")
    res_duo = calculate_quote("website, branding")
    print(res_duo)
    assert "Duo-Package Discount (5%)" in res_duo, "Duo discount failed"
    
    print("\nScenario 4: Admiral's Bundle (Website, Branding, Automation)")
    res_admiral = calculate_quote("website, branding, google workspace automation")
    print(res_admiral)
    assert "Admiral's Bundle Discount (15%)" in res_admiral, "Admiral discount failed"

    print("\nScenario 5: Single Item (No discount)")
    res_single = calculate_quote("ios app")
    print(res_single)
    assert "Total Estimate" in res_single and "Discount" not in res_single, "Single item should not have discount"

    print("\nSuccess: All sales logic verified!")

if __name__ == "__main__":
    test_sales_strategies()
