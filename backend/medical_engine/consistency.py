from typing import List, Dict, Any
from .models import MedicineEntity
import re

class ConsistencyEngine:
    """
    Module: Clinical Consistency Engine
    Detects impossible combinations and logical conflicts in the extracted prescription.
    """
    
    # Route vs Dosage Form Mismatches
    # If route is strictly one type, and instruction/name implies another.
    # Note: Simplified rule-set for HackZen.
    ROUTE_CONFLICTS = {
        "IV": ["tablet", "capsule", "syrup", "ointment", "cream", "tab", "cap"],
        "PO": ["injection", "iv", "im", "infusion", "ointment", "cream"],
        "TOPICAL": ["tablet", "capsule", "syrup", "iv", "im", "injection", "tab", "cap"]
    }
    
    # Impossible frequencies
    IMPOSSIBLE_FREQUENCIES = [
        r"every 1 min", r"every 2 min", r"100 times", r"1000 mg/hr"
    ]

    @staticmethod
    def evaluate_consistency(medicines: List[MedicineEntity]) -> List[Dict[str, Any]]:
        """
        Evaluates cross-field logic for all medicines.
        Returns a list of identified conflicts.
        """
        conflicts = []
        seen_rxnorms = set()
        
        for med in medicines:
            med_name = med.validated_name or med.medicine_name or "Unknown"
            
            # 1. Duplicate Medicine Check
            if med.rxnorm_id:
                if med.rxnorm_id in seen_rxnorms:
                    conflicts.append({
                        "medicine": med_name,
                        "type": "DUPLICATE_MEDICINE",
                        "severity": "WARNING",
                        "message": f"Duplicate active ingredient detected: {med_name}"
                    })
                seen_rxnorms.add(med.rxnorm_id)
            
            # 2. Route vs Form Check
            if med.route:
                route_norm = med.route.upper().strip()
                # Map common routes to conflict categories
                cat = None
                if "IV" in route_norm or "INTRAVENOUS" in route_norm:
                    cat = "IV"
                elif "PO" in route_norm or "ORAL" in route_norm:
                    cat = "PO"
                elif "TOPICAL" in route_norm or "APPLY" in route_norm:
                    cat = "TOPICAL"
                    
                if cat:
                    forbidden_forms = ConsistencyEngine.ROUTE_CONFLICTS.get(cat, [])
                    
                    # Check instruction and medicine name for forbidden forms
                    text_to_check = (med.instruction + " " + med.medicine_name).lower()
                    
                    for form in forbidden_forms:
                        # Ensure we match whole words to avoid partial matches like 'cap' in 'capacity'
                        if re.search(rf"\b{form}\b", text_to_check):
                            conflicts.append({
                                "medicine": med_name,
                                "type": "ROUTE_CONFLICT",
                                "severity": "CRITICAL",
                                "message": f"Route '{med.route}' conflicts with dosage form '{form}'"
                            })
                            # Assign error code
                            med.error_code = "ROUTE_CONFLICT"
                            break
                            
            # 3. Impossible Frequency Check
            if med.frequency:
                freq_lower = med.frequency.lower()
                for imp in ConsistencyEngine.IMPOSSIBLE_FREQUENCIES:
                    if re.search(imp, freq_lower):
                        conflicts.append({
                            "medicine": med_name,
                            "type": "IMPOSSIBLE_FREQUENCY",
                            "severity": "CRITICAL",
                            "message": f"Clinically impossible frequency detected: '{med.frequency}'"
                        })
                        break
                        
        return conflicts
