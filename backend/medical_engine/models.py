from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

@dataclass
class ExplainableAI:
    raw_ocr: str
    cv_pipeline_used: str
    normalized_text: str
    extracted_candidate: str
    rapidfuzz_match: str
    reason: str
    confidence: float
    ranked_candidates: List[Dict[str, Any]] = field(default_factory=list)
    alias_used: bool = False

@dataclass
class MedicineEntity:
    medicine_name: str = ""
    validated_name: Optional[str] = None
    status: str = "VERIFIED"
    is_plausible: bool = True
    backend_candidate: str = ""
    rxnorm_id: str = ""
    strength: str = ""
    dosage: str = ""
    frequency: str = ""
    duration: str = ""
    route: str = ""
    instruction: str = ""
    
    # Bounding Box for Heatmap
    bounding_box: List[List[float]] = field(default_factory=list)
    
    # Prescription Block Tracker
    prescription_block: Dict[str, Any] = field(default_factory=dict)
    
    # Confidence metrics
    ocr_confidence: float = 0.0
    parser_confidence: float = 0.0
    validation_confidence: float = 0.0
    final_confidence: float = 0.0
    requires_manual_review: bool = False
    
    # Clinical Safety
    clinical_validation: Dict[str, Any] = field(default_factory=dict)
    
    # XAI block
    explanation: Optional[ExplainableAI] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "medicine_name": self.medicine_name,
            "validated_name": self.validated_name,
            "status": self.status,
            "is_plausible": self.is_plausible,
            "backend_candidate": self.backend_candidate,
            "rxnorm_id": self.rxnorm_id,
            "strength": self.strength,
            "dosage": self.dosage,
            "frequency": self.frequency,
            "duration": self.duration,
            "route": self.route,
            "instruction": self.instruction,
            "bounding_box": self.bounding_box,
            "prescription_block": self.prescription_block,
            "ocr_confidence": round(self.ocr_confidence, 3),
            "parser_confidence": round(self.parser_confidence, 3),
            "validation_confidence": round(self.validation_confidence, 3),
            "final_confidence": round(self.final_confidence, 3),
            "requires_manual_review": self.requires_manual_review,
            "clinical_validation": self.clinical_validation
        }
        
        if self.explanation:
            data["explanation"] = {
                "raw_ocr": self.explanation.raw_ocr,
                "cv_pipeline_used": self.explanation.cv_pipeline_used,
                "normalized_text": self.explanation.normalized_text,
                "extracted_candidate": self.explanation.extracted_candidate,
                "rapidfuzz_match": self.explanation.rapidfuzz_match,
                "reason": self.explanation.reason,
                "confidence": round(self.explanation.confidence, 3),
                "ranked_candidates": self.explanation.ranked_candidates,
                "alias_used": self.explanation.alias_used
            }
            
        return data
