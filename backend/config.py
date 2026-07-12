import os

# Define the global OCR engine to use. 
# Supported values: "easy", "paddle"
OCR_ENGINE = os.getenv("OCR_ENGINE", "paddle")

class Config:
    """
    Central configuration for the MediScript AI Medical Engine.
    """
    
    # Validation Thresholds
    RAPIDFUZZ_MIN_SCORE = float(os.getenv("RAPIDFUZZ_MIN_SCORE", "60.0"))
    CONFIDENCE_REVIEW_THRESHOLD = float(os.getenv("CONFIDENCE_REVIEW_THRESHOLD", "0.85"))
    
    # Confidence Engine Weights
    WEIGHT_OCR = float(os.getenv("WEIGHT_OCR", "0.30"))
    WEIGHT_PARSER = float(os.getenv("WEIGHT_PARSER", "0.20"))
    WEIGHT_VALIDATION = float(os.getenv("WEIGHT_VALIDATION", "0.50"))
    
    # Penalties and Bonuses
    ALIAS_PENALTY = float(os.getenv("ALIAS_PENALTY", "0.05"))
    RXNORM_BONUS = float(os.getenv("RXNORM_BONUS", "0.05"))
    LOW_CONFIDENCE_PENALTY_MULTIPLIER = float(os.getenv("LOW_CONFIDENCE_PENALTY_MULTIPLIER", "0.80"))
    
    # Output Settings
    MAX_RANKED_CANDIDATES = int(os.getenv("MAX_RANKED_CANDIDATES", "5"))
    
config = Config()
