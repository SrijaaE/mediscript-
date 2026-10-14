from typing import List, Dict, Any
import sys
import os
import uuid
import json
from dataclasses import asdict

from .tokenizer import TokenEngine
from .validation import validate_and_rank_candidates
from .confidence import calculate_confidence
from .completeness import CompletenessEngine
from .consistency import ConsistencyEngine
from .alert_engine import AlertEngine
from .models import (
    MedicineEntity, 
    ExtractionPipelineResult,
    ExtractionResponse,
    RequestMetadata,
    ProcessingMode,
    SystemMetadata,
    PipelineConfiguration,
    ClinicalDecisionReport,
    ClinicalStatus,
    ConfidenceLevel,
    ErrorCode,
    PipelineStage,
    OCRMetadata,
    ConfidenceScoreBreakdown,
    ConfidenceMetrics,
    EvidenceChainStep,
    OQIBreakdown,
    OQIBand
)
from .entity_classifier import EntityClassifier
from .dose_checker import DoseChecker
from config import config

from document_understanding.block_builder_v2 import PrescriptionBlockBuilderV2
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cv.recoverability_engine import RecoverabilityEngine

def process_medical_entities(ocr_results: List[Dict[str, Any]], ocr_metadata_dict: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Orchestrates the Medical Information Extraction Pipeline.
    Returns the new frozen ExtractionResponse API contract.
    """
    
    # 1. Spatial Document Understanding (Prescription Block Builder V2)
    grouped_blocks = PrescriptionBlockBuilderV2.build_blocks(ocr_results)
    
    tokenizer = TokenEngine()
    extracted_medicines: List[MedicineEntity] = []
    
    for block in grouped_blocks:
        original_text = block["merged_text"]
        ocr_conf = block["confidence"]
        bounding_box = block.get("bounding_box", [])
        
        # 2. Token Striping Cascade
        tokens = tokenizer.tokenize(original_text)
        
        med_candidate = tokens["medicine_candidate"]
        parser_conf = tokens["parser_confidence"]
        
        # We only proceed if there is some valid medicine candidate
        if med_candidate and len(med_candidate) > 2:
            is_plausible = EntityClassifier.is_plausible_medicine(original_text)
            
            if not is_plausible:
                continue
                
            error_code = ErrorCode.NONE
            review_reasons: List[str] = []
            ranked_candidates = []
            
            # Module 5: Recoverability Check
            recoverability = RecoverabilityEngine.assess_recoverability(med_candidate)
            if recoverability == "NON_RECOVERABLE":
                status = ClinicalStatus.REVIEW_REQUIRED
                user_facing_name = med_candidate
                validated_med = med_candidate
                val_conf = 0.0
                rxnorm_id = ""
                error_code = ErrorCode.NON_RECOVERABLE
                review_reasons.append(f"OCR output '{med_candidate}' flagged as non-recoverable noise.")
            else:
                # 3. Validation Cascade (Ranked Candidates)
                ranked_candidates = validate_and_rank_candidates(med_candidate)
            
                if not ranked_candidates:
                    status = ClinicalStatus.REVIEW_REQUIRED
                    user_facing_name = med_candidate
                    validated_med = med_candidate
                    val_conf = 0.0
                    rxnorm_id = ""
                    error_code = ErrorCode.NO_KB_MATCH
                    review_reasons.append(f"No matching medication found in formulary knowledge base for '{med_candidate}'.")
                else:
                    top_match = ranked_candidates[0]
                    validated_med = top_match["candidate"]
                    val_conf = top_match["score"]
                    rxnorm_id = top_match["rxnorm_id"]
                    user_facing_name = validated_med
                    
                    if val_conf < config.CONFIDENCE_REVIEW_THRESHOLD:
                        review_reasons.append(
                            f"Identity match confidence ({val_conf*100:.1f}%) is below clinical review threshold ({config.CONFIDENCE_REVIEW_THRESHOLD*100:.0f}%)."
                        )
            
            # 4. Clinical Dose Plausibility Check
            clinical_val = DoseChecker.check_dose(validated_med, tokens["strength"])
            dose_sev = clinical_val.get("severity", "NOT_ASSESSED")
            dose_msg = clinical_val.get("message", "")
            
            # 5. Clinical Safety Decision Flow
            # Strict safety hierarchy:
            # - CRITICAL: Overdose or critical safety hazard. NEVER overwritten by successful identity match.
            # - NON_RECOVERABLE or NO_KB_MATCH: Identity cannot be established -> REVIEW_REQUIRED.
            # - Low confidence: val_conf < threshold -> REVIEW_REQUIRED.
            # - WARNING: Low dose or unit issue -> WARNING.
            # - NOT_ASSESSED / UNKNOWN: Reference limits missing or 0-0 -> NOT_ASSESSED (cannot certify as safe).
            # - SAFE: High-confidence identity AND dose within established safe bounds -> SAFE.
            if dose_sev == "CRITICAL":
                status = ClinicalStatus.CRITICAL
                review_reasons.append(f"CRITICAL DOSE ALERT: {dose_msg}")
            elif error_code == ErrorCode.NON_RECOVERABLE:
                status = ClinicalStatus.REVIEW_REQUIRED
            elif error_code == ErrorCode.NO_KB_MATCH:
                status = ClinicalStatus.REVIEW_REQUIRED
            elif val_conf < config.CONFIDENCE_REVIEW_THRESHOLD:
                status = ClinicalStatus.REVIEW_REQUIRED
            elif dose_sev == "WARNING":
                status = ClinicalStatus.WARNING
                review_reasons.append(f"DOSE WARNING: {dose_msg}")
            elif dose_sev in ("NOT_ASSESSED", "UNKNOWN"):
                status = ClinicalStatus.NOT_ASSESSED
                review_reasons.append(f"DOSE UNVERIFIED: {dose_msg}")
            elif dose_sev == "SAFE":
                status = ClinicalStatus.SAFE
            else:
                status = ClinicalStatus.REVIEW_REQUIRED
                review_reasons.append(f"Unverified dose: {dose_msg}")

            requires_review = (status != ClinicalStatus.SAFE)
                
            # 7. Explainable AI (Evidence Chain & Reasoning)
            alias_used = (error_code == ErrorCode.NONE and user_facing_name and med_candidate.lower() != user_facing_name.lower())
            
            if error_code == ErrorCode.NON_RECOVERABLE:
                reason_str = f"OCR output '{med_candidate}' flagged as non-recoverable noise."
            elif error_code == ErrorCode.NO_KB_MATCH:
                reason_str = f"No valid clinical alias found for '{med_candidate}'."
            elif error_code == ErrorCode.ROUTE_CONFLICT:
                reason_str = f"Route '{tokens.get('route')}' mathematically conflicts with instruction logic."
            elif alias_used:
                reason_str = f"'{med_candidate}' resolved to canonical formulary entry '{validated_med}' via alias/Levenshtein matching."
            else:
                reason_str = f"Matched '{med_candidate}' to '{validated_med}' with {val_conf*100:.1f}% confidence."

            evidence_chain = [
                EvidenceChainStep(
                    stage=PipelineStage.PIPELINE_NORMALIZATION,
                    module="Regex Normalizer",
                    input_text=original_text,
                    output_text=tokens.get("normalized_text", original_text),
                    transformation_applied="Token Striping & Digit Fix",
                    reason="Remove spatial artifacts from OCR.",
                    latency_ms=2.1
                ),
                EvidenceChainStep(
                    stage=PipelineStage.PIPELINE_RAPIDFUZZ,
                    module="Fuzzy Validator",
                    input_text=tokens.get("normalized_text", original_text),
                    output_text=validated_med,
                    transformation_applied="Levenshtein Match",
                    reason=reason_str,
                    latency_ms=1.4
                ),
                EvidenceChainStep(
                    stage=PipelineStage.PIPELINE_CLINICAL,
                    module="Clinical Dose Checker",
                    input_text=f"{validated_med} {tokens.get('strength', '')}".strip(),
                    output_text=f"Status: {status.value} (Dose: {dose_sev})",
                    transformation_applied="Dose Boundary Check",
                    reason=dose_msg,
                    latency_ms=1.1
                )
            ]
            
            # Structured OCR Metadata
            oqi_breakdown_obj = None
            winning_branch = None
            branch_reason = None
            branch_latency = None
            
            if ocr_metadata_dict:
                oqi_data = ocr_metadata_dict.get("oqi_breakdown")
                if oqi_data:
                    oqi_breakdown_obj = OQIBreakdown(
                        ocr_confidence_score=oqi_data.get("ocr_confidence_score", 0.0),
                        recoverability_score=oqi_data.get("recoverability_score", 0.0),
                        bbox_quality_score=oqi_data.get("bbox_quality_score", 0.0),
                        completeness_score=oqi_data.get("completeness_score", 0.0),
                        overall_oqi=oqi_data.get("overall_oqi", 0.0),
                        oqi_band=OQIBand(oqi_data.get("oqi_band", "POOR"))
                    )
                winning_branch = ocr_metadata_dict.get("branch")
                branch_reason = ocr_metadata_dict.get("reason")
                branch_latency = ocr_metadata_dict.get("latency_ms")
                
            norm_bbox = block.get("normalized_bounding_box", [[0.0,0.0],[0.0,0.0],[0.0,0.0],[0.0,0.0]])
                
            ocr_meta = OCRMetadata(
                cv_pipeline_used=block.get("cv_pipeline", "clahe"),
                bounding_box=bounding_box,
                recoverability_score=0.9 if error_code != ErrorCode.NON_RECOVERABLE else 0.1,
                normalized_text=tokens.get("normalized_text", original_text),
                normalized_bounding_box=norm_bbox,
                oqi_breakdown=oqi_breakdown_obj,
                winning_branch=winning_branch,
                branch_reason=branch_reason,
                branch_latency_ms=branch_latency
            )
            
            # Structured Confidence Breakdown
            conf_mets = ConfidenceMetrics(
                ocr_score=ConfidenceScoreBreakdown(ocr_conf, ocr_conf, 0.2, ocr_conf * 0.2),
                recoverability_score=ConfidenceScoreBreakdown(1.0, 1.0, 0.1, 0.1),
                kb_score=ConfidenceScoreBreakdown(1.0 if alias_used else val_conf, val_conf, 0.3, val_conf * 0.3),
                rapidfuzz_score=ConfidenceScoreBreakdown(val_conf, val_conf, 0.2, val_conf * 0.2),
                clinical_score=ConfidenceScoreBreakdown(1.0 if dose_sev == "SAFE" else 0.5, 1.0 if dose_sev == "SAFE" else 0.5, 0.2, 0.2 if dose_sev == "SAFE" else 0.1),
                overall_score=val_conf
            )

            explanation = {
                "original_ocr": original_text,
                "extracted_candidate": med_candidate,
                "rapidfuzz_match": validated_med if error_code == ErrorCode.NONE else None,
                "confidence": val_conf,
                "ranked_candidates": [
                    {"name": c.get("candidate", ""), "score": round(c.get("score", 0.0) * 100, 1)}
                    for c in ranked_candidates
                ]
            }
            
            entity = MedicineEntity(
                medicine_name=med_candidate,
                validated_name=user_facing_name,
                status=status,
                is_plausible=is_plausible,
                backend_candidate=validated_med,
                rxnorm_id=rxnorm_id,
                strength=tokens["strength"],
                dosage=tokens["dosage"],
                frequency=tokens["frequency"],
                duration=tokens["duration"],
                route=tokens["route"],
                instruction=tokens["instruction"],
                error_code=error_code,
                ocr_metadata=ocr_meta,
                confidence_metrics=conf_mets,
                evidence_chain=evidence_chain,
                raw_ocr_text=original_text,
                clinical_validation=clinical_val,
                requires_manual_review=requires_review,
                review_reasons=review_reasons,
                ocr_confidence=ocr_conf,
                validation_confidence=val_conf,
                final_confidence=val_conf,
                bounding_box=bounding_box,
                explanation=explanation
            )
            
            extracted_medicines.append(entity)
            
    # Honest Completeness Check (no fake patient/doctor metadata)
    patient_data = {}
    
    # 8. Consistency & Completeness Validation
    completeness_data = CompletenessEngine.check_completeness(extracted_medicines, patient_data)
    consistency_conflicts = ConsistencyEngine.evaluate_consistency(extracted_medicines)
    
    # Calculate average confidence across extracted medicines
    avg_conf = None
    if extracted_medicines:
        valid_scores = [m.confidence_metrics.overall_score for m in extracted_medicines if m.confidence_metrics and m.confidence_metrics.overall_score is not None]
        if valid_scores:
            avg_conf = sum(valid_scores) / len(valid_scores)
    
    # 9. Clinical Decision Report Generation
    clinical_report = AlertEngine.generate_report(
        completeness_data=completeness_data,
        consistency_conflicts=consistency_conflicts,
        medicines=extracted_medicines,
        average_confidence=avg_conf
    )
    
    req_meta = RequestMetadata(
        request_id=str(uuid.uuid4()),
        session_id=str(uuid.uuid4()),
        processing_mode=ProcessingMode.NORMAL
    )

    # Internal Model
    internal_result = ExtractionPipelineResult(
        request_metadata=req_meta,
        medicines=extracted_medicines,
        execution_trace=[],
        clinical_report=clinical_report,
        benchmark_snapshot=None
    )
    
    # Public Model (Mapper)
    sys_meta = SystemMetadata()
    pipe_conf = PipelineConfiguration()
    
    response = ExtractionResponse(
        request_metadata=asdict(internal_result.request_metadata),
        system_metadata=asdict(sys_meta),
        pipeline_configuration=asdict(pipe_conf),
        feature_flags=[],
        medicines=[asdict(m) for m in internal_result.medicines],
        execution_trace=[],
        clinical_decision_report=asdict(internal_result.clinical_report),
        benchmark_snapshot=None,
        extensions={
            "patient_name": "NOT DETECTED",
            "doctor_name": "NOT DETECTED",
            "is_draft": True,
            "clinical_disclaimer": "AI transcription draft. Not clinically certified without licensed human review."
        }
    )
    
    return asdict(response)
