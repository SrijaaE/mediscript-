from fpdf import FPDF
from datetime import datetime

def generate_prescription_pdf(patient_name: str, doctor_name: str, medicines: list) -> bytes:
    """
    Generates a professional digital prescription PDF.
    Returns the PDF as bytes.
    """
    pdf = FPDF()
    pdf.add_page()
    
    # Add Header
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, "MediScript AI - Verified Digital Prescription", ln=True, align='C')
    pdf.ln(10)
    
    # Add Meta Info
    pdf.set_font("helvetica", size=12)
    pdf.cell(0, 8, f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 8, f"Doctor: {doctor_name if doctor_name else 'N/A'}", ln=True)
    pdf.cell(0, 8, f"Patient: {patient_name if patient_name else 'N/A'}", ln=True)
    pdf.ln(10)
    
    # Add Medicines
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "Prescribed Medicines:", ln=True)
    pdf.set_font("helvetica", size=12)
    
    for idx, med in enumerate(medicines, 1):
        name = med.get('validated_name', 'Unknown')
        
        display_text = f"{idx}. {name}"
        if med.get('strength'): display_text += f" {med['strength']}"
        
        meta = []
        if med.get('dosage'): meta.append(f"Dosage: {med['dosage']}")
        if med.get('frequency'): meta.append(f"Freq: {med['frequency']}")
        if med.get('duration'): meta.append(f"Dur: {med['duration']}")
        
        if meta:
            display_text += f"  ({', '.join(meta)})"
            
        pdf.cell(0, 8, display_text, ln=True)
        
    pdf.ln(20)
    
    # Add Footer
    pdf.set_font("helvetica", 'I', 10)
    pdf.cell(0, 10, "This document was digitally verified and structured by MediScript AI.", ln=True, align='C')
    
    # output() returns a bytearray in fpdf2
    return bytes(pdf.output())
