from typing import List
from .models import MedicineEntity

def check_completeness(medicines: List[MedicineEntity], patient_data: dict = None) -> dict:
    """
    Verifies if all critical fields exist across the extracted medicines.
    """
    if not patient_data:
        patient_data = {}
        
    missing_global = []
    if not patient_data.get("patient_name"): missing_global.append("patient_name")
    if not patient_data.get("doctor_name"): missing_global.append("doctor_name")
    if not patient_data.get("date"): missing_global.append("date")
    
    medicine_reports = []
    
    for med in medicines:
        missing = []
        if not med.medicine_name: missing.append("medicine_name")
        if not med.strength and not med.dosage: missing.append("strength_or_dosage")
        if not med.frequency: missing.append("frequency")
        if not med.duration: missing.append("duration")
        
        medicine_reports.append({
            "medicine": med.medicine_name or "Unknown",
            "missing_fields": missing,
            "is_complete": len(missing) == 0
        })
        
    return {
        "global_missing": missing_global,
        "medicine_completeness": medicine_reports,
        "is_fully_complete": len(missing_global) == 0 and all(r["is_complete"] for r in medicine_reports)
    }
