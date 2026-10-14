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
            if isinstance(med, dict):
                med_name = med.get("validated_name") or med.get("medicine_name") or "Unknown"
                clinical_val = med.get("clinical_validation") or {}
                med_status = med.get("status")
            else:
                med_name = getattr(med, 'validated_name', None) or getattr(med, 'medicine_name', None) or "Unknown"
                clinical_val = getattr(med, 'clinical_validation', None) or {}
                med_status = getattr(med, 'status', None)
                
            dose_sev = clinical_val.get("severity") or (clinical_val.get("dose_validation") or {}).get("severity")
            dose_msg = (
                clinical_val.get("message") or 
                clinical_val.get("reason") or 
                (clinical_val.get("dose_validation") or {}).get("reason") or 
                (clinical_val.get("dose_validation") or {}).get("message") or 
                ""
            )
            
            if dose_sev == "CRITICAL" or med_status == ClinicalStatus.CRITICAL:
                critical_alerts.append(ClinicalAlert(
                    severity=ClinicalStatus.CRITICAL,
                    medicine=med_name,
                    message=dose_msg or "Dose exceeds maximum established reference dose. Potential overdose hazard.",
                    action_required="Do NOT dispense. Immediate prescriber consultation required."
                ))
            elif dose_sev == "WARNING" or med_status == ClinicalStatus.WARNING:
                warnings.append(ClinicalAlert(
                    severity=ClinicalStatus.WARNING,
                    medicine=med_name,
                    message=dose_msg or "Dose out of standard formulary reference range.",
                    action_required="Pharmacist to verify dosage with prescriber."
                ))
            elif dose_sev in ("NOT_ASSESSED", "UNKNOWN") or med_status == ClinicalStatus.NOT_ASSESSED:
                warnings.append(ClinicalAlert(
                    severity=ClinicalStatus.WARNING,
                    medicine=med_name,
                    message=dose_msg or "Dose reference bounds are unestablished in formulary knowledge base.",
                    action_required="Pharmacist to verify safe dosing against clinical formulary."
                ))
                
        # 4. Determine Overall Status & Reason (Defensive: Never default unassessed/missing to SAFE)
        def _get_status(m):
            s = m.get("status") if isinstance(m, dict) else getattr(m, 'status', None)
            return s.value if hasattr(s, 'value') else s

        if not medicines:
            overall_status = ClinicalStatus.REVIEW_REQUIRED
            review_required = True
            review_reason = "No prescription medications detected in document."
        elif len(critical_alerts) > 0 or any(_get_status(m) == ClinicalStatus.CRITICAL.value for m in medicines):
            overall_status = ClinicalStatus.CRITICAL
            review_required = True
            review_reason = "Critical clinical safety alerts detected (overdose hazard or severe conflict)."
        elif any(_get_status(m) == ClinicalStatus.REVIEW_REQUIRED.value for m in medicines):
            overall_status = ClinicalStatus.REVIEW_REQUIRED
            review_required = True
            review_reason = "One or more medications require clinical verification before dispensing."
        elif len(warnings) > 0 or any(_get_status(m) == ClinicalStatus.WARNING.value for m in medicines):
            overall_status = ClinicalStatus.WARNING
            review_required = True
            review_reason = "Clinical warnings or unassessed dose limits detected."
        else:
            all_safe = all(_get_status(m) == ClinicalStatus.SAFE.value for m in medicines)
            if all_safe and len(warnings) == 0 and len(critical_alerts) == 0:
                overall_status = ClinicalStatus.SAFE
                review_required = False
                review_reason = None
            else:
                overall_status = ClinicalStatus.REVIEW_REQUIRED
                review_required = True
                review_reason = "Prescription items have unverified parameters."
            
        # 5. Determine Confidence Band
        if average_confidence is not None and average_confidence >= 0.85:
            conf_band = ConfidenceLevel.HIGH
        elif average_confidence is not None and average_confidence >= 0.60:
            conf_band = ConfidenceLevel.MEDIUM
        else:
            conf_band = ConfidenceLevel.LOW
            if not review_required:
                overall_status = ClinicalStatus.REVIEW_REQUIRED
                review_required = True
                review_reason = "Overall OCR confidence is too low for safe inference."
            
        # 6. Recommendation Action
        if overall_status == ClinicalStatus.CRITICAL:
            rec = RecommendationAction.REJECT
        elif review_required:
            rec = RecommendationAction.REVIEW
        else:
            rec = RecommendationAction.APPROVE

        # Calculate clinical safety score based on alerts
        if not medicines or average_confidence is None:
            safety_score = None
        else:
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
