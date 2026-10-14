from fpdf import FPDF
from datetime import datetime
from typing import List, Dict, Any, Optional

def generate_prescription_pdf(
    patient_name: str, 
    doctor_name: str, 
    medicines: List[Dict[str, Any]], 
    is_verified: bool = False,
    clinical_report: Optional[Dict[str, Any]] = None
) -> bytes:
    """
    Generates a prescription PDF.
    
    Safety Rules:
    1. Unreviewed prescriptions or records with CRITICAL/REVIEW_REQUIRED status 
       cannot be exported as verified prescriptions.
    2. Missing medicine names never print literal 'None'.
    3. Output is explicitly labeled as a transcription draft until certified by a human clinician.
    4. Unsupported digital signatures and automated clinical clearance claims are omitted.
    5. Raw OCR text and review reasons are preserved for human clinician review.
    """
    has_critical = any(
        m.get("status") == "CRITICAL" or 
        (m.get("clinical_validation", {}) or {}).get("severity") == "CRITICAL"
        for m in medicines
    )
    has_unreviewed = any(
        m.get("requires_manual_review", True) or 
        m.get("status") in ("REVIEW_REQUIRED", "CRITICAL", "NOT_ASSESSED", None)
        for m in medicines
    )
    
    if is_verified and (has_critical or has_unreviewed):
        raise ValueError(
            "Cannot export unreviewed or clinically critical prescription as verified. "
            "Licensed clinician manual review and verification is required."
        )

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # 1. Header Banner
    pdf.set_font("helvetica", 'B', 16)
    if is_verified:
        pdf.cell(0, 10, "MediScript AI - Clinician Verified Prescription", ln=True, align='C')
    else:
        pdf.cell(0, 10, "MediScript AI - Prescription Transcription Draft", ln=True, align='C')
        
    pdf.set_font("helvetica", 'B', 10)
    if is_verified:
        pdf.set_text_color(0, 128, 0)
        pdf.cell(0, 6, "STATUS: CLINICALLY VERIFIED BY LICENSED PRACTITIONER", ln=True, align='C')
    else:
        pdf.set_text_color(180, 50, 50)
        pdf.cell(0, 6, "STATUS: DRAFT / UNVERIFIED - REQUIRES CLINICIAN REVIEW PRIOR TO DISPENSING", ln=True, align='C')
    
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    
    # 2. Meta Info Section
    pdf.set_font("helvetica", size=10)
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}", ln=True)
    pdf.cell(0, 6, f"Doctor: {doctor_name if doctor_name and doctor_name.strip() else 'NOT DETECTED / UNVERIFIED'}", ln=True)
    pdf.cell(0, 6, f"Patient: {patient_name if patient_name and patient_name.strip() else 'NOT DETECTED / UNVERIFIED'}", ln=True)
    pdf.cell(0, 6, f"Export Classification: {'Clinician Verified' if is_verified else 'Transcription Draft (Pre-Clinical)'}", ln=True)
    pdf.ln(5)
    
    # 3. Prescribed Medicines Section
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(0, 8, "Extracted Medications:", ln=True)
    pdf.ln(2)
    
    for idx, med in enumerate(medicines, 1):
        raw_name = med.get('validated_name')
        if not raw_name or str(raw_name).strip().lower() == 'none':
            raw_name = med.get('medicine_name')
        if not raw_name or str(raw_name).strip().lower() == 'none':
            raw_name = med.get('raw_ocr_text')
        if not raw_name or str(raw_name).strip().lower() == 'none':
            raw_name = 'Unidentified Medication'
            
        strength = med.get('strength') or ''
        status = med.get('status') or 'NOT_ASSESSED'
        requires_review = med.get('requires_manual_review', True)
        
        pdf.set_font("helvetica", 'B', 10)
        display_title = f"{idx}. {raw_name}"
        if strength:
            display_title += f" ({strength})"
            
        if status == "CRITICAL":
            display_title += " [CRITICAL ALERT]"
        elif requires_review or status != "SAFE":
            display_title += f" [{status} - REVIEW REQUIRED]"
        else:
            display_title += " [SAFE]"
            
        pdf.cell(0, 6, display_title, ln=True)
        
        # Details & Posology
        pdf.set_font("helvetica", size=9)
        meta_items = []
        if med.get('dosage'): meta_items.append(f"Dosage: {med['dosage']}")
        if med.get('frequency'): meta_items.append(f"Freq: {med['frequency']}")
        if med.get('duration'): meta_items.append(f"Dur: {med['duration']}")
        if med.get('route'): meta_items.append(f"Route: {med['route']}")
        if med.get('instruction'): meta_items.append(f"Instructions: {med['instruction']}")
        
        if meta_items:
            pdf.cell(0, 5, f"    Posology: {', '.join(meta_items)}", ln=True)
            
        # Clinical safety & review annotations
        raw_ocr = med.get('raw_ocr_text') or med.get('medicine_name') or ''
        if raw_ocr and raw_ocr != raw_name:
            pdf.set_text_color(100, 100, 100)
            pdf.cell(0, 5, f"    Raw OCR Text: \"{raw_ocr}\"", ln=True)
            pdf.set_text_color(0, 0, 0)
            
        clinical_val = med.get('clinical_validation') or {}
        if clinical_val and clinical_val.get('message'):
            dose_msg = clinical_val.get('message')
            dose_sev = clinical_val.get('severity', 'UNKNOWN')
            pdf.cell(0, 5, f"    Dose Assessment ({dose_sev}): {dose_msg}", ln=True)
            
        review_reasons = med.get('review_reasons') or []
        if review_reasons:
            pdf.set_text_color(180, 50, 50)
            for reason in review_reasons:
                pdf.cell(0, 5, f"    ! Review Reason: {reason}", ln=True)
            pdf.set_text_color(0, 0, 0)
            
        pdf.ln(2)
        
    pdf.ln(5)
    
    # 4. Clinician Verification Sign-Off Block
    pdf.set_font("helvetica", 'B', 10)
    pdf.cell(0, 6, "Clinician Verification Sign-off:", ln=True)
    pdf.set_font("helvetica", size=9)
    pdf.cell(0, 5, "I certify that I have independently reviewed the original prescription scan and verified the transcription above.", ln=True)
    pdf.ln(3)
    pdf.cell(0, 5, "Reviewing Clinician Name: ________________________________  License #: ___________________", ln=True)
    pdf.cell(0, 5, "Signature: _______________________________________________  Date: ________________________", ln=True)
    pdf.ln(8)
    
    # 5. Regulatory & Clinical Disclaimer
    pdf.set_font("helvetica", 'I', 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 4, "AI TRANSCRIPTION DRAFT - NOT CERTIFIED FOR CLINICAL DISPENSING WITHOUT LICENSED CLINICIAN REVIEW.", ln=True, align='C')
    pdf.cell(0, 4, "MediScript AI does not prescribe, diagnose, or dispense medications.", ln=True, align='C')
    
    return bytes(pdf.output())
