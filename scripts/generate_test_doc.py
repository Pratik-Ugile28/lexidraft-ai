"""Generate a sample legal document PDF for testing."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from datetime import datetime
import os

def create_sample_legal_doc():
    """Create a sample Non-Disclosure Agreement PDF."""
    
    # Output path
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'uploads')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'sample_nda.pdf')
    
    # Create document
    doc = SimpleDocTemplate(output_path, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
    
    # Create styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        textColor='black',
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=11,
        textColor='black',
        spaceAfter=6,
        spaceBefore=6,
        fontName='Helvetica-Bold'
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=10,
        alignment=TA_JUSTIFY,
        spaceAfter=6,
        leading=14
    )
    
    # Build document content
    elements = []
    
    # Title
    elements.append(Paragraph("MUTUAL NON-DISCLOSURE AGREEMENT", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Date and parties
    today = datetime.now().strftime("%B %d, %Y")
    elements.append(Paragraph(f"<b>Effective Date:</b> {today}", body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Preamble
    preamble = """This Non-Disclosure Agreement ("Agreement") is entered into as of the date above by and between 
    ABC Corporation, a Delaware corporation ("Disclosing Party"), and XYZ Technologies, Inc., a California corporation 
    ("Receiving Party"). Both parties agree to the terms and conditions set forth herein."""
    elements.append(Paragraph(preamble, body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Section 1
    elements.append(Paragraph("1. CONFIDENTIAL INFORMATION", heading_style))
    section1 = """For purposes of this Agreement, "Confidential Information" means all non-public information 
    disclosed by one party to the other, including but not limited to: trade secrets, business plans, financial 
    information, technical data, software, source code, specifications, designs, customer lists, pricing information, 
    and any other proprietary information marked as confidential or that reasonably should be understood to be confidential."""
    elements.append(Paragraph(section1, body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Section 2
    elements.append(Paragraph("2. OBLIGATIONS OF RECEIVING PARTY", heading_style))
    section2 = """The Receiving Party agrees to: (a) maintain the Confidential Information in strict confidence; 
    (b) limit access to the Confidential Information to employees and contractors who have a need to know and who 
    have been bound by confidentiality obligations; (c) use the Confidential Information solely for the purpose of 
    evaluating the potential business relationship between the parties; and (d) protect the Confidential Information 
    using the same degree of care used to protect its own confidential information, but no less than reasonable care."""
    elements.append(Paragraph(section2, body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Section 3
    elements.append(Paragraph("3. TERM AND TERMINATION", heading_style))
    section3 = """This Agreement shall commence on the Effective Date and shall continue for a period of three (3) years, 
    unless earlier terminated by either party upon thirty (30) days' written notice to the other party. The obligations 
    of the Receiving Party with respect to the Confidential Information shall survive termination of this Agreement for 
    a period of two (2) years following the date of termination."""
    elements.append(Paragraph(section3, body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Section 4
    elements.append(Paragraph("4. EXCEPTIONS", heading_style))
    section4 = """The obligations set forth herein shall not apply to any Confidential Information that: (a) is or 
    becomes publicly available through no breach of this Agreement; (b) is rightfully received by the Receiving Party 
    from a third party without restriction; (c) is independently developed by the Receiving Party without use of or 
    reference to the Confidential Information; or (d) is required to be disclosed by law or court order, provided that 
    the Receiving Party provides prompt notice to the Disclosing Party to allow for protective measures."""
    elements.append(Paragraph(section4, body_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Section 5
    elements.append(Paragraph("5. NO LICENSE OR OBLIGATION", heading_style))
    section5 = """Nothing in this Agreement grants any license or other rights to the Confidential Information, 
    and neither party is obligated to disclose any information or to enter into any further business relationship. 
    All Confidential Information remains the sole and exclusive property of the Disclosing Party."""
    elements.append(Paragraph(section5, body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Signature section
    elements.append(Paragraph("IN WITNESS WHEREOF, the parties have executed this Agreement as of the Effective Date.", body_style))
    elements.append(Spacer(1, 0.3*inch))
    
    elements.append(Paragraph("<b>ABC CORPORATION</b>", body_style))
    elements.append(Spacer(1, 0.15*inch))
    elements.append(Paragraph("By: _________________________", body_style))
    elements.append(Paragraph("Name: John Smith", body_style))
    elements.append(Paragraph("Title: Chief Legal Officer", body_style))
    elements.append(Paragraph("Date: _______________", body_style))
    
    elements.append(Spacer(1, 0.3*inch))
    
    elements.append(Paragraph("<b>XYZ TECHNOLOGIES, INC.</b>", body_style))
    elements.append(Spacer(1, 0.15*inch))
    elements.append(Paragraph("By: _________________________", body_style))
    elements.append(Paragraph("Name: Jane Doe", body_style))
    elements.append(Paragraph("Title: General Counsel", body_style))
    elements.append(Paragraph("Date: _______________", body_style))
    
    # Build PDF
    doc.build(elements)
    print(f"✅ Sample legal document created: {output_path}")

if __name__ == "__main__":
    create_sample_legal_doc()
