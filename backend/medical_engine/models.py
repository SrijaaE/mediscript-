from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

# ==========================================
# 1. ENUMS (Strict Data Contracts)
# ==========================================

class ClinicalStatus(str, Enum):
    SAFE = "SAFE"
    WARNING = "WARNING"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    CRITICAL = "CRITICAL"
    FAILED = "FAILED"
    NOT_ASSESSED = "NOT_ASSESSED"

class ExecutionStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

class ErrorCode(str, Enum):
    NONE = "NONE"
    OCR_FAILURE = "OCR_FAILURE"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    NON_RECOVERABLE = "NON_RECOVERABLE"
    NO_KB_MATCH = "NO_KB_MATCH"
    DOSE_OUT_OF_RANGE = "DOSE_OUT_OF_RANGE"
    DUPLICATE_MEDICINE = "DUPLICATE_MEDICINE"
    ROUTE_CONFLICT = "ROUTE_CONFLICT"

class PipelineStage(str, Enum):
    PIPELINE_IMAGE = "PIPELINE_IMAGE"
    PIPELINE_CLAHE = "PIPELINE_CLAHE"
    PIPELINE_PADDLE = "PIPELINE_PADDLE"
    PIPELINE_BLOCK_BUILDER = "PIPELINE_BLOCK_BUILDER"
    PIPELINE_NORMALIZATION = "PIPELINE_NORMALIZATION"
    PIPELINE_RECOVERABILITY = "PIPELINE_RECOVERABILITY"
    PIPELINE_KB = "PIPELINE_KB"
    PIPELINE_RAPIDFUZZ = "PIPELINE_RAPIDFUZZ"
    PIPELINE_CLINICAL = "PIPELINE_CLINICAL"
    PIPELINE_FUSION = "PIPELINE_FUSION"
    PIPELINE_XAI = "PIPELINE_XAI"

class ProcessingMode(str, Enum):
    NORMAL = "NORMAL"
    DEMO = "DEMO"
    BENCHMARK = "BENCHMARK"
    JUDGE = "JUDGE"

class ConfidenceLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class RecommendationAction(str, Enum):
    APPROVE = "APPROVE"
    REVIEW = "REVIEW"
    REJECT = "REJECT"

class OQIBand(str, Enum):
    EXCELLENT = "EXCELLENT"
    GOOD = "GOOD"
    FAIR = "FAIR"
    POOR = "POOR"

# ==========================================
# 2. NESTED SCHEMAS
# ==========================================

@dataclass
class RequestMetadata:
    request_id: str
    session_id: str
    processing_mode: ProcessingMode

@dataclass
class SystemMetadata:
    platform: str = "MediScript AI"
    api_version: str = "1.0.0"
    schema_version: str = "1.0.0"
    pipeline_version: str = "Tier-1.0"
    generated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    ocr_engine: str = "PaddleOCR"
    detection_model: str = "PP-OCRv3"
    recognition_model: str = "PP-OCRv4"
    knowledge_base_version: str = "1.0"

@dataclass
class PipelineConfiguration:
    adaptive_cv_enabled: bool = True
    parallel_ocr: bool = True
    recoverability_threshold: float = 0.3
    rapidfuzz_threshold: float = 85.0
    clinical_validation_enabled: bool = True

@dataclass
class FeatureFlags:
    feature: str
    enabled: bool
    version: str
    status: str

@dataclass
class ConfidenceScoreBreakdown:
    raw_score: float
    normalized_score: float
    weight: float
    contribution: float

@dataclass
class ConfidenceMetrics:
    ocr_score: ConfidenceScoreBreakdown
    recoverability_score: ConfidenceScoreBreakdown
    kb_score: ConfidenceScoreBreakdown
    rapidfuzz_score: ConfidenceScoreBreakdown
    clinical_score: ConfidenceScoreBreakdown
    overall_score: float

@dataclass
class OQIBreakdown:
    ocr_confidence_score: float
    recoverability_score: float
    bbox_quality_score: float
    completeness_score: float
    overall_oqi: float
    oqi_band: OQIBand

@dataclass
class OCRMetadata:
    cv_pipeline_used: str
    bounding_box: List[List[float]]
    recoverability_score: float
    normalized_text: str
    normalized_bounding_box: List[List[float]] = field(default_factory=lambda: [[0.0,0.0],[0.0,0.0],[0.0,0.0],[0.0,0.0]])
    oqi_breakdown: Optional[OQIBreakdown] = None
    winning_branch: Optional[str] = None
    branch_reason: Optional[str] = None
    branch_latency_ms: Optional[float] = None

@dataclass
class EvidenceChainStep:
    stage: PipelineStage
    module: str
    input_text: str
    output_text: str
    transformation_applied: str
    reason: str
    latency_ms: float

@dataclass
class ExecutionTraceStage:
    stage_id: PipelineStage
    parent_stage: Optional[PipelineStage]
    sequence: int
    module: str
    start_time: str
    end_time: str
    latency_ms: float
    status: ExecutionStatus
    details: str
    input_size: Optional[int] = None
    output_size: Optional[int] = None
    memory_used: Optional[float] = None

@dataclass
class BenchmarkComparison:
    baseline: float
    current: float
    improvement: str

@dataclass
class BenchmarkSnapshot:
    processing_time_ms: float
    pipeline_latency: float
    ocr_engine: str
    knowledge_base_size: int
    medicines_detected: int
    review_percentage: float
    cer: Optional[BenchmarkComparison] = None
    wer: Optional[BenchmarkComparison] = None
    precision: Optional[BenchmarkComparison] = None
    recall: Optional[BenchmarkComparison] = None
    f1: Optional[BenchmarkComparison] = None

@dataclass
class ClinicalAlert:
    severity: ClinicalStatus
    medicine: str
    message: str
    action_required: str

@dataclass
class ClinicalDecisionReport:
    overall_status: ClinicalStatus = ClinicalStatus.REVIEW_REQUIRED
    confidence_level: ConfidenceLevel = ConfidenceLevel.LOW
    clinical_safety_score: Optional[float] = None
    completeness_score: Optional[float] = None
    warnings: List[ClinicalAlert] = field(default_factory=list)
    critical_alerts: List[ClinicalAlert] = field(default_factory=list)
    review_required: bool = True
    recommendation: RecommendationAction = RecommendationAction.REVIEW
    review_reason: Optional[str] = None

# ==========================================
# 3. CORE DOMAIN ENTITY
# ==========================================

@dataclass
class MedicineEntity:
    medicine_name: str = ""
    validated_name: Optional[str] = None
    status: ClinicalStatus = ClinicalStatus.REVIEW_REQUIRED
    is_plausible: bool = True
    backend_candidate: str = ""
    rxnorm_id: str = ""
    strength: str = ""
    dosage: str = ""
    frequency: str = ""
    duration: str = ""
    route: str = ""
    instruction: str = ""
    
    # Nested Explainability 2.0 Contracts
    ocr_metadata: Optional[OCRMetadata] = None
    confidence_metrics: Optional[ConfidenceMetrics] = None
    evidence_chain: List[EvidenceChainStep] = field(default_factory=list)
    error_code: ErrorCode = ErrorCode.NONE

    # Contract & Safety Fields
    raw_ocr_text: str = ""
    clinical_validation: Optional[Dict[str, Any]] = None
    requires_manual_review: bool = True
    review_reasons: List[str] = field(default_factory=list)
    ocr_confidence: Optional[float] = None
    validation_confidence: Optional[float] = None
    final_confidence: Optional[float] = None
    bounding_box: List[List[float]] = field(default_factory=list)
    explanation: Optional[Dict[str, Any]] = None

# ==========================================
# 4. INTERNAL & PUBLIC MODELS
# ==========================================

@dataclass
class ExtractionPipelineResult:
    """Internal Domain Model: Passed around between backend engines."""
    request_metadata: RequestMetadata
    medicines: List[MedicineEntity]
    execution_trace: List[ExecutionTraceStage]
    clinical_report: ClinicalDecisionReport
    benchmark_snapshot: Optional[BenchmarkSnapshot] = None
    
@dataclass
class ExtractionResponse:
    """Public API Contract: What the frontend React application consumes."""
    request_metadata: Dict[str, Any]
    system_metadata: Dict[str, Any]
    pipeline_configuration: Dict[str, Any]
    feature_flags: List[Dict[str, Any]]
    medicines: List[Dict[str, Any]]
    execution_trace: List[Dict[str, Any]]
    clinical_decision_report: Dict[str, Any]
    benchmark_snapshot: Optional[Dict[str, Any]] = None
    extensions: Dict[str, Any] = field(default_factory=dict)
