import os
import logging
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

logger = logging.getLogger(__name__)

# --- CONFIGURATION ---
LOGO_PATH = "logo.png"
OUTPUT_DIR = "generated_estimates"

# --- ADD THIS HELPER FOR THE BACKGROUND ---
def add_background_graphics(canvas, doc):
    """Draws the header and footer graphics on every page."""
    canvas.saveState()
    # You would need 'header_wave.png' and 'footer_wave.png' 
    # cropped from your template image.
    try:
        # Drawing the top-right wave
        # canvas.drawImage("header_wave.png", 0, 0, width=letter[0], height=letter[1])
        pass 
    except:
        pass
    canvas.restoreState()

def generate_estimate_pdf(client_name: str, project_name: str, line_items: list):
    logger.info(f"📄 Generating PDF estimate for {client_name} - {project_name}")
    
    # 1. Setup File Path
    # Use absolute path for reliability in Cloud Run / local
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    abs_output_dir = os.path.join(base_dir, OUTPUT_DIR)
    
    if not os.path.exists(abs_output_dir):
        os.makedirs(abs_output_dir)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Estimate_{client_name.replace(' ', '_')}_{timestamp}.pdf"
    filepath = os.path.join(abs_output_dir, filename)

    doc = SimpleDocTemplate(filepath, pagesize=letter, 
                            rightMargin=50, leftMargin=50, 
                            topMargin=50, bottomMargin=50)
    elements = []
    styles = getSampleStyleSheet()

    # Custom Styles to match the image
    styles.add(ParagraphStyle(name='ClientInfo', fontSize=10, leading=12))
    styles.add(ParagraphStyle(name='SubjectLine', fontSize=11, fontName='Helvetica-Bold', spaceBefore=15))

    # --- 1. HEADER (Logo and Date) ---
    # In the image, the date is on the right, logo on the left
    try:
        if not os.path.isabs(LOGO_PATH):
            potential_logo = os.path.join(os.path.dirname(__file__), LOGO_PATH)
        else:
            potential_logo = LOGO_PATH
    except Exception:
        potential_logo = "logo.png" # Fallback

    logo = Image(potential_logo, width=1.8*inch, height=0.6*inch)
    logo.hAlign = 'LEFT'
    
    date_para = Paragraph(f"<b>Date: {datetime.now().strftime('%d %B %Y')}</b>", styles["Normal"])
    
    header_data = [[logo, date_para]]
    header_table = Table(header_data, colWidths=[4*inch, 2.5*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 0.4*inch))

    # --- 2. ADDRESS & SUBJECT ---
    elements.append(Paragraph(f"<b>To:</b><br/>{client_name}<br/>123 Anywhere St.", styles["ClientInfo"]))
    elements.append(Paragraph(f"Subject: {project_name}", styles["SubjectLine"]))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Dear Muhammad Patel,", styles["Normal"])) # Replace with dynamic name
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph("We are writing to provide a quotation for the following items:", styles["Normal"]))
    elements.append(Spacer(1, 0.2*inch))

    # --- 3. THE TABLE ---
    # Note the color #F1D9AD to match the tan header in your image
    table_data = [['No.', 'Description', 'Quantity', 'Unit', 'Price']]
    
    for i, item in enumerate(line_items, 1):
        table_data.append([
            str(i),
            Paragraph(item.get('description', ''), styles["BodyText"]),
            "1", # Quantity placeholder
            "Pcs",
            f"${float(item.get('price', 0)):,.2f}"
        ])

    t = Table(table_data, colWidths=[0.5*inch, 3.2*inch, 0.8*inch, 0.7*inch, 1.3*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F1D9AD")), # Tan Header
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (0,-1), 'CENTER'), # Center 'No.' column
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 10),
        ('TOPPADDING', (0,0), (-1,0), 10),
    ]))
    elements.append(t)

    # --- 4. SIGNATURE ---
    elements.append(Spacer(1, 0.8*inch))
    sig_data = [["", "Sincerely,"], ["", ""], ["", "Alfredo Torres"], ["", "Procurement Manager"]]
    sig_table = Table(sig_data, colWidths=[4*inch, 2.5*inch])
    sig_table.setStyle(TableStyle([('ALIGN', (1,0), (1,-1), 'LEFT')]))
    elements.append(sig_table)

    # Build with Background
    doc.build(elements, onFirstPage=add_background_graphics, onLaterPages=add_background_graphics)
    return filepath