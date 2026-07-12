import csv
import re
from pathlib import Path
from typing import Dict, Any

DRUG_DB_FILE = Path(__file__).parent.parent / "database" / "drug_database.csv"
DOSE_DB = {}

try:
    with open(DRUG_DB_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("drug_name", "").strip().upper()
            if name:
                min_d = row.get("min_dose", "").strip()
                max_d = row.get("max_dose", "").strip()
                unit = row.get("dose_unit", "").strip().lower()
                if min_d and max_d:
                    try:
                        DOSE_DB[name] = {
                            "min": float(min_d),
                            "max": float(max_d),
                            "unit": unit
                        }
                    except ValueError:
                        pass
except FileNotFoundError:
    pass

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
            
        med_key = medicine_name.upper()
        if med_key not in DOSE_DB:
            return result
            
        bounds = DOSE_DB[med_key]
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
