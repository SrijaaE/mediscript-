from typing import List, Dict, Any
from .models import ClinicalDecisionReport, ClinicalStatus, ConfidenceLevel, ErrorCode, ClinicalAlert, RecommendationAction
import logging

class AlertEngine:
    """
    Module: Clinical Alert Engine
    Consumes completeness, consistency, and dose check results to generate
    highly structured alerts and the final ClinicalDecisionReport.
    """

    @staticmethod
    def generate_report(completeness_data: Dict[str, Any], 
                        consistency_conflicts: List[Dict[str, Any]], 
                        medicines: List[Any], 
                        average_confidence: float) -> ClinicalDecisionReport:
        
        warnings: List[ClinicalAlert] = []
        critical_alerts: List[ClinicalAlert] = []
        
        # 1. Process Completeness Warnings
        for med_rep in completeness_data.get("medicine_reports", []):
            if med_rep["missing_fields"]:
                missing_str = ", ".join(med_rep["missing_fields"])
                warnings.append(ClinicalAlert(
                    severity=ClinicalStatus.WARNING,
                    medicine=med_rep["medicine_name"],
                    message=f"Missing critical fields: {missing_str}",
                    action_required="Pharmacist to verify missing fields with doctor."
                ))
                
        # 2. Process Consistency Conflicts
        for conflict in consistency_conflicts:
            severity = ClinicalStatus(conflict['severity'])
            alert = ClinicalAlert(
                severity=severity,
                medicine=conflict['medicine'],
                message=conflict['message'],
                action_required="Reject and consult prescribing physician." if severity == ClinicalStatus.CRITICAL else "Pharmacist review required."
            )
            if severity == ClinicalStatus.CRITICAL:
                critical_alerts.append(alert)
            else:
                warnings.append(alert)
                
        # 3. Process Dose Alerts from Medicines
        for med in medicines:
            med_name = med.validated_name or med.medicine_name or "Unknown"
            dose_val = med.clinical_validation.get("dose_validation", {}) if hasattr(med, 'clinical_validation') and med.clinical_validation else {}
            
            if dose_val.get("severity") == "CRITICAL":
                critical_alerts.append(ClinicalAlert(
                    severity=ClinicalStatus.CRITICAL,
                    medicine=med_name,
                    message=f"Dose {med.strength} exceeds max safe dose of {dose_val.get('max_dose', 'Unknown')}",
                    action_required="Do NOT dispense. Immediate doctor consultation required."
                ))
                
            elif dose_val.get("severity") == "WARNING":
                warnings.append(ClinicalAlert(
                    severity=ClinicalStatus.WARNING,
                    medicine=med_name,
                    message="Dose out of standard range.",
                    action_required="Pharmacist to verify dosage."
                ))
                
        # 4. Determine Overall Status & Reason
        overall_status = ClinicalStatus.SAFE
        review_required = False
        review_reason = None
        
        if len(critical_alerts) > 0:
            overall_status = ClinicalStatus.CRITICAL
            review_required = True
            review_reason = "Critical clinical safety conflicts detected."
        elif len(warnings) > 2:
            overall_status = ClinicalStatus.WARNING
            review_required = True
            review_reason = "Multiple missing fields or dose warnings detected."
        elif any(med.status == ClinicalStatus.REVIEW_REQUIRED for med in medicines):
            overall_status = ClinicalStatus.REVIEW_REQUIRED
            review_required = True
            review_reason = "One or more medicines failed structural extraction or validation."
            
        # 5. Determine Confidence Band
        if average_confidence >= 0.85:
            conf_band = ConfidenceLevel.HIGH
        elif average_confidence >= 0.60:
            conf_band = ConfidenceLevel.MEDIUM
        else:
            conf_band = ConfidenceLevel.LOW
            if not review_required:
                overall_status = ClinicalStatus.REVIEW_REQUIRED
                review_required = True
                review_reason = "Overall OCR confidence is too low for safe inference."
            
        # 6. Recommendation Action
        if review_required:
            if overall_status == ClinicalStatus.CRITICAL:
                rec = RecommendationAction.REJECT
            else:
                rec = RecommendationAction.REVIEW
        else:
            rec = RecommendationAction.APPROVE

        # Calculate clinical safety score based on alerts
        safety_score = 1.0
        safety_score -= (len(critical_alerts) * 0.40)
        safety_score -= (len(warnings) * 0.10)
        safety_score = max(0.0, safety_score)
        
        return ClinicalDecisionReport(
            overall_status=overall_status,
            confidence_level=conf_band,
            clinical_safety_score=safety_score,
            completeness_score=completeness_data.get("overall_score", 0.0),
            warnings=warnings,
            critical_alerts=critical_alerts,
            review_required=review_required,
            recommendation=rec,
            review_reason=review_reason
        )
