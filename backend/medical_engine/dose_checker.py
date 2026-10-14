import re
from typing import Dict, Any
from .knowledge_base_service import KnowledgeBaseService

class DoseChecker:
    @staticmethod
    def check_dose(medicine_name: str, extracted_strength: str) -> Dict[str, Any]:
        """
        Validates the extracted dose against clinical safety bounds.
        Returns both top-level and nested dose_validation attributes for consistent contract access.
        """
        severity = "NOT_ASSESSED"
        status = "UNESTABLISHED_LIMITS"
        detected_dose = extracted_strength or "None"
        reason = "No dosage strength detected in transcription." if not extracted_strength else "Medicine not in clinical safety database."
        expected_range = "NOT ESTABLISHED"
        max_dose = "NOT ESTABLISHED"
        recommendation = "Independent clinical/pharmacist verification required prior to dispensing."

        if not medicine_name or not extracted_strength:
            return DoseChecker._build_result(
                severity, status, detected_dose, reason, expected_range, max_dose, recommendation
            )
            
        kb_service = KnowledgeBaseService()
        drug_data = kb_service.get_drug(medicine_name)
        
        if not drug_data or drug_data.get("dose_min") is None or drug_data.get("dose_max") is None:
            reason = "Dose reference limits are unavailable in formulary database."
            return DoseChecker._build_result(
                severity, status, detected_dose, reason, expected_range, max_dose, recommendation
            )
            
        bounds_min = float(drug_data.get("dose_min", 0))
        bounds_max = float(drug_data.get("dose_max", 0))
        bounds_unit = drug_data.get("dose_unit", "").lower()
        
        # When bounds are 0-0, the knowledge base has no established clinical limits
        if bounds_min <= 0 and bounds_max <= 0:
            severity = "NOT_ASSESSED"
            status = "UNESTABLISHED_LIMITS"
            reason = "Dose reference bounds are unestablished (0-0) in formulary knowledge base."
            expected_range = "NOT ESTABLISHED"
            max_dose = "NOT ESTABLISHED"
            recommendation = "Prescriber/Pharmacist must independently verify dosage prior to dispensing."
            return DoseChecker._build_result(
                severity, status, detected_dose, reason, expected_range, max_dose, recommendation
            )

        bounds = {
            "min": bounds_min,
            "max": bounds_max,
            "unit": bounds_unit
        }
        
        expected_range = f"{bounds['min']} - {bounds['max']} {bounds['unit']}"
        max_dose = f"{bounds['max']} {bounds['unit']}"
        
        # Parse extracted strength
        match = re.search(r'(\d+(?:\.\d+)?)\s*([a-zA-Z%]+)', extracted_strength.lower())
        if not match:
            severity = "NOT_ASSESSED"
            status = "PARSE_ERROR"
            reason = f"Could not parse extracted strength format: '{extracted_strength}'."
            return DoseChecker._build_result(
                severity, status, detected_dose, reason, expected_range, max_dose, recommendation
            )
            
        val = float(match.group(1))
        unit = match.group(2).strip()
        
        if unit != bounds["unit"]:
            severity = "WARNING"
            status = "UNIT_MISMATCH"
            reason = f"Unit mismatch: extracted '{unit}', formulary reference expects '{bounds['unit']}'."
            recommendation = "Verify unit conversion carefully before proceeding."
            return DoseChecker._build_result(
                severity, status, detected_dose, reason, expected_range, max_dose, recommendation
            )
            
        if val > bounds["max"]:
            severity = "CRITICAL"
            status = "OVERDOSE"
            reason = f"Prescribed dose ({val} {unit}) exceeds maximum established reference dose ({bounds['max']} {bounds['unit']}). Potential overdose hazard."
            recommendation = "Do NOT dispense. Immediate prescriber consultation required."
        elif bounds["min"] > 0 and val < bounds["min"]:
            severity = "WARNING"
            status = "UNDERDOSE"
            reason = f"Prescribed dose ({val} {unit}) is below standard formulary reference threshold ({bounds['min']} {bounds['unit']})."
            recommendation = "Verify dose with prescriber (potential sub-therapeutic dose)."
        else:
            severity = "SAFE"
            status = "VALID"
            reason = f"Prescribed dose ({val} {unit}) is within standard formulary reference range ({bounds['min']} - {bounds['max']} {bounds['unit']})."
            recommendation = "Dose within established formulary reference limits."
            
        return DoseChecker._build_result(
            severity, status, detected_dose, reason, expected_range, max_dose, recommendation
        )

    @staticmethod
    def _build_result(
        severity: str,
        status: str,
        detected_dose: str,
        reason: str,
        expected_range: str,
        max_dose: str,
        recommendation: str
    ) -> Dict[str, Any]:
        nested = {
            "severity": severity,
            "status": status,
            "detected_dose": detected_dose,
            "reason": reason,
            "message": reason,
            "expected_range": expected_range,
            "max_dose": max_dose,
            "recommendation": recommendation
        }
        return {
            "severity": severity,
            "status": status,
            "message": reason,
            "reason": reason,
            "detected_dose": detected_dose,
            "expected_range": expected_range,
            "max_dose": max_dose,
            "recommendation": recommendation,
            "dose_validation": nested
        }
