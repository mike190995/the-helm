import os
import sys
# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.pdf import generate_estimate_pdf

def test_pdf():
    client_name = "Muhammad Patel"
    project_name = "Simple Web Design"
    line_items = [
        {"description": "Web Design Foundation", "price": 2500},
        {"description": "Blog Integration", "price": 1500}
    ]
    
    print("⏳ Starting PDF generation...")
    filepath = generate_estimate_pdf(client_name, project_name, line_items)
    print(f"✅ PDF generated at: {filepath}")
    
    if os.path.exists(filepath):
        print("📁 File exists and verified.")
    else:
        print("❌ File was NOT created.")

if __name__ == "__main__":
    test_pdf()
