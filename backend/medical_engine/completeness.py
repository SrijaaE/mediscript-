from typing import List, Dict, Any
from .models import MedicineEntity

class CompletenessEngine:
    """
    Module: Prescription Completeness Engine
    Calculates a deterministic Completeness Score based on weighted presence of fields.
    """
    
    # Weights for individual medicine scoring
    MEDICINE_WEIGHTS = {
        "medicine_name": 0.40,
        "strength_or_dosage": 0.30,
        "frequency": 0.15,
        "duration": 0.10,
        "route": 0.05
    }

    @staticmethod
    def calculate_medicine_score(med: MedicineEntity) -> float:
        score = 0.0
        
        if med.validated_name or med.medicine_name:
            score += CompletenessEngine.MEDICINE_WEIGHTS["medicine_name"]
            
        if med.strength or med.dosage:
            score += CompletenessEngine.MEDICINE_WEIGHTS["strength_or_dosage"]
            
        if med.frequency:
            score += CompletenessEngine.MEDICINE_WEIGHTS["frequency"]
            
        if med.duration:
            score += CompletenessEngine.MEDICINE_WEIGHTS["duration"]
            
        if med.route:
            score += CompletenessEngine.MEDICINE_WEIGHTS["route"]
            
        return min(score, 1.0)

    @staticmethod
    def check_completeness(medicines: List[MedicineEntity], patient_data: dict = None) -> Dict[str, Any]:
        """
        Calculates the overall Completeness Score.
        """
        if not patient_data:
            patient_data = {}
            
        missing_global = []
        if not patient_data.get("patient_name"): missing_global.append("patient_name")
        if not patient_data.get("doctor_name"): missing_global.append("doctor_name")
        if not patient_data.get("date"): missing_global.append("date")
        
        # Calculate Patient Header Score (10% of overall)
        header_score = 1.0
        if missing_global:
            header_score = max(0.0, 1.0 - (len(missing_global) * 0.33))
            
        if not medicines:
            return {
                "overall_score": 0.0,
                "global_missing": missing_global,
                "medicine_reports": []
            }
            
        medicine_reports = []
        total_med_score = 0.0
        
        for med in medicines:
            missing = []
            if not med.medicine_name: missing.append("medicine_name")
            if not med.strength and not med.dosage: missing.append("strength_or_dosage")
            if not med.frequency: missing.append("frequency")
            if not med.duration: missing.append("duration")
            if not med.route: missing.append("route")
            
            score = CompletenessEngine.calculate_medicine_score(med)
            total_med_score += score
            
            medicine_reports.append({
                "medicine_name": med.validated_name or med.medicine_name or "Unknown",
                "score": score,
                "missing_fields": missing
            })
            
        avg_med_score = total_med_score / len(medicines)
        
        # Final weighted score: 90% medicines, 10% header
        overall_score = (avg_med_score * 0.90) + (header_score * 0.10)
        
        return {
            "overall_score": overall_score,
            "global_missing": missing_global,
            "medicine_reports": medicine_reports
        }
