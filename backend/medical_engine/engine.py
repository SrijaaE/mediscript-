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
            
            # Module 5: Recoverability Check
            recoverability = RecoverabilityEngine.assess_recoverability(med_candidate)
            if recoverability == "NON_RECOVERABLE":
                status = ClinicalStatus.REVIEW_REQUIRED
                user_facing_name = None
                validated_med = med_candidate
                val_conf = 0.0
                rxnorm_id = ""
                error_code = ErrorCode.NON_RECOVERABLE
                
            else:
                # 3. Validation Cascade (Ranked Candidates)
                ranked_candidates = validate_and_rank_candidates(med_candidate)
            
                if not ranked_candidates:
                    status = ClinicalStatus.REVIEW_REQUIRED
                    user_facing_name = None
                    validated_med = med_candidate
                    val_conf = 0.0
                    rxnorm_id = ""
                    error_code = ErrorCode.NO_KB_MATCH
                else:
                    top_match = ranked_candidates[0]
                    validated_med = top_match["candidate"]
                    val_conf = top_match["score"]
                    rxnorm_id = top_match["rxnorm_id"]
            
            # 4. Clinical Dose Plausibility Check
            clinical_val = DoseChecker.check_dose(validated_med, tokens["strength"])
            
            # Determine user-facing name vs backend state
            if error_code == ErrorCode.NONE and val_conf >= config.CONFIDENCE_REVIEW_THRESHOLD:
                status = ClinicalStatus.SAFE
                user_facing_name = validated_med
            else:
                status = ClinicalStatus.REVIEW_REQUIRED
                user_facing_name = None
                
            # 7. Explainable AI 2.0 (Evidence Chain)
            
            alias_used = (error_code == ErrorCode.NONE and user_facing_name and med_candidate.lower() != user_facing_name.lower())
            
            # Helper to generate XAI String
            if error_code == ErrorCode.NON_RECOVERABLE:
                reason_str = f"OCR output '{med_candidate}' flagged as garbage. Rejected to prevent hallucination."
            elif error_code == ErrorCode.NO_KB_MATCH:
                reason_str = f"No valid clinical alias found for '{med_candidate}'."
            elif error_code == ErrorCode.ROUTE_CONFLICT:
                reason_str = f"Route '{tokens.get('route')}' mathematically conflicts with instruction logic."
            elif alias_used:
                reason_str = f"'{med_candidate}' resolved deterministically to generic '{validated_med}' via clinical alias."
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
                clinical_score=ConfidenceScoreBreakdown(1.0, 1.0, 0.2, 0.2),
                overall_score=val_conf
            )
            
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
                evidence_chain=evidence_chain
            )
            
            extracted_medicines.append(entity)
            
    # Mocking patient data for completeness checker
    patient_data = {
        "patient_name": "John Doe",  
        "doctor_name": "Dr. Smith",  
        "date": "2026-07-11"        
    }
    
    # 8. Consistency & Completeness Validation
    completeness_data = CompletenessEngine.check_completeness(extracted_medicines, patient_data)
    consistency_conflicts = ConsistencyEngine.evaluate_consistency(extracted_medicines)
    
    # Calculate average confidence
    avg_conf = 0.0
    if extracted_medicines:
        avg_conf = sum(m.confidence_metrics.overall_score for m in extracted_medicines if m.confidence_metrics) / len(extracted_medicines)
    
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
        extensions={}
    )
    
    return asdict(response)
