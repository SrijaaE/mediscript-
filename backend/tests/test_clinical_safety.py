import pytest
import sys
import os
from io import BytesIO

# Ensure backend directory is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medical_engine.dose_checker import DoseChecker
from medical_engine.models import (
    MedicineEntity, 
    ClinicalStatus, 
    ClinicalDecisionReport,
    ErrorCode,
    ConfidenceMetrics,
    ConfidenceScoreBreakdown
)
from medical_engine.alert_engine import AlertEngine
from medical_engine.engine import process_medical_entities
from export.pdf_generator import generate_prescription_pdf
from fastapi.testclient import TestClient
from main import app

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False


class TestClinicalSafetyAndContractRecovery:
    """
    Automated verification suite for MediScript AI - Remediation Batch 1:
    1. Critical dose-validation result cannot be marked SAFE.
    2. Missing dose bounds result in UNKNOWN / NOT ASSESSED.
    3. A REVIEW_REQUIRED medicine displays the correct warning.
    4. Missing confidence values are handled honestly.
    5. Real backend warnings appear in the clinical report.
    6. Unreviewed prescriptions cannot be represented as verified exports.
    7. The PDF never prints literal 'None' as a medicine name.
    """

    # -------------------------------------------------------------
    # 1. Critical dose-validation result cannot be marked SAFE
    # -------------------------------------------------------------
    def test_overdose_detected_as_critical_by_dose_checker(self):
        # Amoxicillin has max_dose=2000mg in knowledge base
        result = DoseChecker.check_dose("Amoxicillin", "5000mg")
        assert result["severity"] == "CRITICAL", f"Expected CRITICAL but got {result['severity']}"
        assert result["status"] == "OVERDOSE"
        assert "exceeds maximum established reference dose" in result["message"]

    def test_critical_dose_never_overwritten_by_fuzzy_match(self):
        # Even with a 100% exact OCR match for 'Amoxicillin', an overdose of 5000mg
        # must result in CRITICAL status, not SAFE
        ocr_blocks = [{
            "text": "Amoxicillin 5000mg take twice daily",
            "merged_text": "Amoxicillin 5000mg take twice daily",
            "confidence": 0.99,
            "bounding_box": [[10, 10], [100, 10], [100, 30], [10, 30]],
            "normalized_bounding_box": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.2], [0.1, 0.2]]
        }]
        
        response = process_medical_entities(ocr_blocks)
        medicines = response["medicines"]
        assert len(medicines) == 1, "Expected 1 extracted medicine"
        
        med = medicines[0]
        assert med["status"] == ClinicalStatus.CRITICAL.value, (
            f"Expected CRITICAL status but got {med['status']}. "
            "A critical dose-validation result must never be marked SAFE!"
        )
        assert med["requires_manual_review"] is True
        assert any("CRITICAL" in r for r in med["review_reasons"])
        
        # Clinical decision report must also reflect CRITICAL
        report = response["clinical_decision_report"]
        assert report["overall_status"] == ClinicalStatus.CRITICAL.value
        assert report["recommendation"] == "REJECT"
        assert len(report["critical_alerts"]) > 0

    # -------------------------------------------------------------
    # 2. Missing dose bounds result in UNKNOWN / NOT ASSESSED
    # -------------------------------------------------------------
    def test_zero_zero_dose_bounds_return_not_assessed(self):
        # Pregabalin has dose_min=0, dose_max=0 in medical_knowledge_base.json
        result = DoseChecker.check_dose("Pregabalin", "75mg")
        assert result["severity"] == "NOT_ASSESSED", f"Expected NOT_ASSESSED but got {result['severity']}"
        assert "unestablished (0-0)" in result["message"]
        assert result["status"] == "UNESTABLISHED_LIMITS"

    def test_missing_bounds_never_default_to_safe_or_auto_overdose(self):
        ocr_blocks = [{
            "text": "Pregabalin 75mg daily",
            "merged_text": "Pregabalin 75mg daily",
            "confidence": 0.95,
            "bounding_box": [[10, 10], [100, 10], [100, 30], [10, 30]],
            "normalized_bounding_box": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.2], [0.1, 0.2]]
        }]
        
        response = process_medical_entities(ocr_blocks)
        med = response["medicines"][0]
        
        # Must be NOT_ASSESSED, NOT SAFE, and NOT CRITICAL
        assert med["status"] == ClinicalStatus.NOT_ASSESSED.value
        assert med["status"] != ClinicalStatus.SAFE.value
        assert med["status"] != ClinicalStatus.CRITICAL.value
        assert med["requires_manual_review"] is True
        assert any("DOSE UNVERIFIED" in r for r in med["review_reasons"])

    # -------------------------------------------------------------
    # 3. A REVIEW_REQUIRED medicine displays the correct warning
    # -------------------------------------------------------------
    def test_unknown_medicine_flagged_with_review_reasons(self):
        ocr_blocks = [{
            "text": "UnkDrugXyz 250mg orally",
            "merged_text": "UnkDrugXyz 250mg orally",
            "confidence": 0.60,
            "bounding_box": [[10, 10], [100, 10], [100, 30], [10, 30]],
            "normalized_bounding_box": [[0.1, 0.1], [0.5, 0.1], [0.5, 0.2], [0.1, 0.2]]
        }]
        
        response = process_medical_entities(ocr_blocks)
        if response["medicines"]:
            med = response["medicines"][0]
            assert med["status"] in (ClinicalStatus.REVIEW_REQUIRED.value, ClinicalStatus.NOT_ASSESSED.value)
            assert med["requires_manual_review"] is True
            assert len(med["review_reasons"]) > 0
            # Preserves name and candidate, never None
            assert med["validated_name"] is not None
            assert med["validated_name"] != "None"

    # -------------------------------------------------------------
    # 4. Missing confidence values are handled honestly
    # -------------------------------------------------------------
    def test_missing_confidence_not_treated_as_zero(self):
        # Verify AlertEngine handles None without treating it as 0.0%
        report = AlertEngine.generate_report(
            completeness_data={"overall_score": 0.9, "missing_fields": []},
            consistency_conflicts=[],
            medicines=[],
            average_confidence=None
        )
        assert report.clinical_safety_score is None, (
            f"Expected None clinical_safety_score when avg confidence is None, got {report.clinical_safety_score}"
        )
        assert report.overall_status == ClinicalStatus.REVIEW_REQUIRED

    def test_missing_patient_data_honestly_reported(self):
        # Empty patient data must not invent "John Doe"
        ocr_blocks = [{
            "text": "Amoxicillin 500mg daily",
            "merged_text": "Amoxicillin 500mg daily",
            "confidence": 0.95,
            "bounding_box": [[10, 10], [100, 10], [100, 30], [10, 30]]
        }]
        response = process_medical_entities(ocr_blocks)
        ext = response.get("extensions", {})
        assert ext.get("patient_name") == "NOT DETECTED"
        assert ext.get("doctor_name") == "NOT DETECTED"
        assert ext.get("is_draft") is True

    # -------------------------------------------------------------
    # 5. Real backend warnings appear in the clinical report
    # -------------------------------------------------------------
    def test_real_backend_warnings_and_alerts_in_report(self):
        med_crit = MedicineEntity(
            medicine_name="Amoxicillin 5000mg",
            validated_name="Amoxicillin",
            status=ClinicalStatus.CRITICAL,
            strength="5000mg",
            requires_manual_review=True,
            review_reasons=["CRITICAL: Overdose exceeding 2000mg ceiling"],
            clinical_validation={"severity": "CRITICAL", "message": "Prescribed dose 5000mg exceeds safe limit 2000mg"}
        )
        med_unassessed = MedicineEntity(
            medicine_name="Pregabalin 75mg",
            validated_name="Pregabalin",
            status=ClinicalStatus.NOT_ASSESSED,
            strength="75mg",
            requires_manual_review=True,
            review_reasons=["DOSE UNVERIFIED: Reference limits unestablished"],
            clinical_validation={"severity": "NOT_ASSESSED", "message": "Reference limits unestablished (0-0)"}
        )
        
        report = AlertEngine.generate_report(
            completeness_data={"overall_score": 0.8},
            consistency_conflicts=[],
            medicines=[med_crit, med_unassessed],
            average_confidence=0.9
        )
        
        assert report.overall_status == ClinicalStatus.CRITICAL
        assert report.recommendation.value == "REJECT"
        assert len(report.critical_alerts) >= 1
        assert "exceeds safe limit" in report.critical_alerts[0].message
        assert len(report.warnings) >= 1
        assert any("unestablished" in w.message for w in report.warnings)

    # -------------------------------------------------------------
    # 6. Unreviewed prescriptions cannot be represented as verified exports
    # -------------------------------------------------------------
    def test_unreviewed_prescription_cannot_export_as_verified(self):
        unreviewed_meds = [{
            "validated_name": "Amoxicillin",
            "medicine_name": "Amoxicillin",
            "status": "REVIEW_REQUIRED",
            "requires_manual_review": True
        }]
        
        with pytest.raises(ValueError, match="Cannot export unreviewed or clinically critical"):
            generate_prescription_pdf("Patient A", "Dr. B", unreviewed_meds, is_verified=True)

    def test_critical_prescription_cannot_export_as_verified(self):
        critical_meds = [{
            "validated_name": "Amoxicillin",
            "medicine_name": "Amoxicillin",
            "status": "CRITICAL",
            "requires_manual_review": True,
            "clinical_validation": {"severity": "CRITICAL", "message": "Overdose"}
        }]
        
        with pytest.raises(ValueError, match="Cannot export unreviewed or clinically critical"):
            generate_prescription_pdf("Patient A", "Dr. B", critical_meds, is_verified=True)

    def test_export_pdf_endpoint_rejects_unverified_verified_request(self):
        client = TestClient(app)
        payload = {
            "patient_name": "Jane Doe",
            "doctor_name": "Dr. Smith",
            "medicines": [{
                "validated_name": "Amoxicillin",
                "status": "CRITICAL",
                "requires_manual_review": True
            }],
            "is_verified": True
        }
        res = client.post("/api/export-pdf", json=payload)
        assert res.status_code == 400
        assert "Cannot export unreviewed or clinically critical" in res.json()["detail"]

    def test_export_draft_succeeds_and_contains_draft_label(self):
        unreviewed_meds = [{
            "validated_name": "Amoxicillin",
            "medicine_name": "Amox 500mg",
            "status": "REVIEW_REQUIRED",
            "requires_manual_review": True,
            "raw_ocr_text": "Amox 500mg",
            "review_reasons": ["Identity confidence below threshold"]
        }]
        
        pdf_bytes = generate_prescription_pdf("Patient A", "Dr. B", unreviewed_meds, is_verified=False)
        assert isinstance(pdf_bytes, bytes)
        assert pdf_bytes.startswith(b"%PDF")
        
        # Verify text in PDF
        if HAS_PYPDF:
            reader = PdfReader(BytesIO(pdf_bytes))
            text = "".join([page.extract_text() for page in reader.pages])
            assert "Prescription Transcription Draft" in text
            assert "STATUS: DRAFT / UNVERIFIED" in text
            assert "AI TRANSCRIPTION DRAFT - NOT CERTIFIED" in text

    # -------------------------------------------------------------
    # 7. The PDF never prints literal 'None' as a medicine name
    # -------------------------------------------------------------
    def test_pdf_never_prints_literal_none(self):
        test_meds = [
            {
                "validated_name": None,
                "medicine_name": None,
                "raw_ocr_text": None,
                "strength": "500mg",
                "status": "NOT_ASSESSED"
            },
            {
                "validated_name": "None",
                "medicine_name": "None",
                "raw_ocr_text": "Amoxciln 250mg",
                "strength": "250mg",
                "status": "REVIEW_REQUIRED"
            },
            {
                "validated_name": None,
                "medicine_name": "Paracetamol",
                "strength": "650mg",
                "status": "SAFE"
            }
        ]
        
        pdf_bytes = generate_prescription_pdf("Patient A", "Dr. B", test_meds, is_verified=False)
        assert isinstance(pdf_bytes, bytes)
        assert pdf_bytes.startswith(b"%PDF")
        
        if HAS_PYPDF:
            reader = PdfReader(BytesIO(pdf_bytes))
            full_text = "".join([page.extract_text() for page in reader.pages])
            
            # None must never appear as a medicine name item like "1. None" or "2. None"
            assert "1. None" not in full_text
            assert "2. None" not in full_text
            assert "3. None" not in full_text
            assert "Unidentified Medication" in full_text or "Amoxciln 250mg" in full_text
            assert "Paracetamol" in full_text
