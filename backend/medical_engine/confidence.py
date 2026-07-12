def calculate_confidence(ocr_conf: float, parser_conf: float, val_conf: float, alias_used: bool = False, rxnorm_found: bool = False) -> dict:
    """
    Calculates the final Explainable AI confidence score by blending 
    the raw OCR certainty, the Tokenization Parser certainty, 
    and the Validation certainty, factoring in Alias and RxNorm metadata.
    """
    
    # Base Weighting
    final_conf = (ocr_conf * 0.3) + (parser_conf * 0.2) + (val_conf * 0.5)
    
    # Penalize if an alias was required (since it's a heuristic intervention)
    if alias_used:
        final_conf -= 0.05
        
    # Bonus if RxNorm verification succeeded
    if rxnorm_found:
        final_conf += 0.05
        
    # Strict penalty if validation drops too low
    if val_conf < 0.85:
        final_conf *= 0.8  # Penalty factor
        
    final_conf = max(0.0, min(1.0, final_conf))
    
    return {
        "ocr_confidence": round(ocr_conf, 3),
        "parser_confidence": round(parser_conf, 3),
        "validation_confidence": round(val_conf, 3),
        "final_confidence": round(final_conf, 3),
        "requires_manual_review": final_conf < 0.85
    }
