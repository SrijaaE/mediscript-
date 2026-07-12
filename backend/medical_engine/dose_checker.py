import re
from typing import Dict, Any
from .knowledge_base_service import KnowledgeBaseService

class DoseChecker:
    @staticmethod
    def check_dose(medicine_name: str, extracted_strength: str) -> Dict[str, Any]:
        """
        Validates the extracted dose against clinical safety bounds.
        """
        result = {
            "dose_validation": {
                "severity": "UNKNOWN",
                "detected_dose": extracted_strength or "None",
                "reason": "No dosage strength detected" if not extracted_strength else "Medicine not in clinical safety database.",
                "expected_range": "N/A",
                "recommendation": "Manual pharmacist review recommended."
            }
        }
        
        if not medicine_name or not extracted_strength:
            return result
            
        kb_service = KnowledgeBaseService()
        drug_data = kb_service.get_drug(medicine_name)
        
        if not drug_data or drug_data.get("dose_min") is None or drug_data.get("dose_max") is None:
            result["dose_validation"]["reason"] = "Dose range unavailable in knowledge base"
            return result
            
        bounds = {
            "min": drug_data["dose_min"],
            "max": drug_data["dose_max"],
            "unit": drug_data.get("dose_unit", "").lower()
        }
        
        expected_str = f"{bounds['min']} - {bounds['max']} {bounds['unit']}"
        result["dose_validation"]["expected_range"] = expected_str
        
        # Parse extracted strength
        match = re.search(r'(\d+(?:\.\d+)?)\s*([a-zA-Z%]+)', extracted_strength.lower())
        if not match:
            result["dose_validation"]["reason"] = "Could not parse extracted strength format."
            return result
            
        val = float(match.group(1))
        unit = match.group(2).strip()
        
        if unit != bounds["unit"]:
            result["dose_validation"]["severity"] = "WARNING"
            result["dose_validation"]["reason"] = f"Unit mismatch. Expected {bounds['unit']}, got {unit}."
            result["dose_validation"]["recommendation"] = "Verify unit conversion carefully."
            return result
            
        if val < bounds["min"]:
            result["dose_validation"]["severity"] = "CRITICAL"
            result["dose_validation"]["reason"] = f"Dose ({val}{unit}) is BELOW minimum safe threshold."
            result["dose_validation"]["recommendation"] = f"Alert Prescriber: Dose is sub-therapeutic. Expected >={bounds['min']}{bounds['unit']}."
        elif val > bounds["max"]:
            result["dose_validation"]["severity"] = "CRITICAL"
            result["dose_validation"]["reason"] = f"Dose ({val}{unit}) is ABOVE maximum safe threshold."
            result["dose_validation"]["recommendation"] = f"Alert Prescriber: Potential overdose. Expected <={bounds['max']}{bounds['unit']}."
        else:
            result["dose_validation"]["severity"] = "SAFE"
            result["dose_validation"]["reason"] = "Dose is within normal clinical limits."
            result["dose_validation"]["recommendation"] = "Proceed with dispensing."
            
        return result
