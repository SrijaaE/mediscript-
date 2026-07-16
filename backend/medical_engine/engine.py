from typing import List, Dict, Any

from .tokenizer import TokenEngine
from .validation import validate_and_rank_candidates
from .confidence import calculate_confidence
from .completeness import check_completeness
from .models import MedicineEntity, ExplainableAI
from .entity_classifier import EntityClassifier

from .dose_checker import DoseChecker
from config import config

from document_understanding.block_builder_v2 import PrescriptionBlockBuilderV2
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cv.recoverability_engine import RecoverabilityEngine

def process_medical_entities(ocr_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Orchestrates the Medical Information Extraction Pipeline.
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
                
            # Module 5: Recoverability Check
            recoverability = RecoverabilityEngine.assess_recoverability(med_candidate)
            if recoverability == "NON_RECOVERABLE":
                status = "REVIEW_REQUIRED"
                user_facing_name = None
                validated_med = med_candidate
                val_conf = 0.0
                val_reason = "Catastrophic structural OCR failure. Non-recoverable."
                rxnorm_id = ""
                alias_used = False
                ranked_candidates = []
                
            else:
                # 3. Validation Cascade (Ranked Candidates)
                ranked_candidates = validate_and_rank_candidates(med_candidate)
            
                if not ranked_candidates:
                    status = "REVIEW_REQUIRED"
                    user_facing_name = None
                    validated_med = med_candidate
                    val_conf = 0.0
                    val_reason = "No valid candidates found above threshold."
                    rxnorm_id = ""
                    alias_used = False
                else:
                    top_match = ranked_candidates[0]
                    validated_med = top_match["candidate"]
                    val_conf = top_match["score"]
                    val_reason = top_match["reason"]
                    rxnorm_id = top_match["rxnorm_id"]
                    alias_used = top_match["is_alias_used"]
            
            # 4. Clinical Dose Plausibility Check
            clinical_val = DoseChecker.check_dose(validated_med, tokens["strength"])
            
            # 5. Confidence Calculation
            conf_metrics = calculate_confidence(ocr_conf, parser_conf, val_conf, clinical_val["dose_validation"]["severity"])
            
            # Determine user-facing name vs backend state
            if ranked_candidates and not conf_metrics["requires_manual_review"] and val_conf >= config.CONFIDENCE_REVIEW_THRESHOLD:
                status = "VERIFIED"
                user_facing_name = validated_med
            else:
                status = "REVIEW_REQUIRED"
                user_facing_name = None
                
            # 6. Entity Construction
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
                bounding_box=bounding_box,
                prescription_block={
                    "block_id": block.get("block_id", 0),
                    "bounding_box": bounding_box,
                    "block_confidence": ocr_conf
                },
                ocr_confidence=conf_metrics["ocr_confidence"],
                parser_confidence=conf_metrics["parser_confidence"],
                validation_confidence=conf_metrics["validation_confidence"],
                final_confidence=conf_metrics["final_confidence"],
                requires_manual_review=conf_metrics["requires_manual_review"],
                clinical_validation=clinical_val
            )
            
            # 7. Explainable AI Structuring
            entity.explanation = ExplainableAI(
                raw_ocr=original_text,
                cv_pipeline_used=block.get("cv_pipeline", "clahe"),
                normalized_text=tokens.get("normalized_text", original_text),
                extracted_candidate=med_candidate,
                rapidfuzz_match=validated_med,
                reason=val_reason,
                confidence=conf_metrics["final_confidence"],
                ranked_candidates=ranked_candidates,
                alias_used=alias_used
            )
            
            extracted_medicines.append(entity)
            
    # Mocking patient data for completeness checker
    patient_data = {
        "patient_name": "John Doe",  
        "doctor_name": "Dr. Smith",  
        "date": "2026-07-11"        
    }
    
    # 8. Completeness Checker
    completeness_data = check_completeness(extracted_medicines, patient_data)
    
    return {
        "patient_name": patient_data["patient_name"],
        "doctor_name": patient_data["doctor_name"],
        "date": patient_data["date"],
        "medicines": [m.to_dict() for m in extracted_medicines],
        "completeness_report": completeness_data
    }
