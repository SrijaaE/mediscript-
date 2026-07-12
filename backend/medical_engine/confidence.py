def calculate_confidence(ocr_conf: float, parser_conf: float, val_conf: float, clinical_severity: str) -> dict:
    """
    Calculates the final Explainable AI confidence score:
    OCR 30% + Parser 20% + KB Match 20% + RapidFuzz 20% + Clinical 10%
    """
    kb_match = 1.0 if val_conf >= 0.8 else val_conf
    rf_score = val_conf
    
    if clinical_severity in ("SAFE", "UNKNOWN"):
        clinical_score = 1.0
    elif clinical_severity == "WARNING":
        clinical_score = 0.5
    else:
        clinical_score = 0.0
        
    final_conf = (ocr_conf * 0.3) + (parser_conf * 0.2) + (kb_match * 0.2) + (rf_score * 0.2) + (clinical_score * 0.1)
    final_conf = max(0.0, min(1.0, final_conf))
    
    return {
        "ocr_confidence": round(ocr_conf, 3),
        "parser_confidence": round(parser_conf, 3),
        "validation_confidence": round(val_conf, 3),
        "final_confidence": round(final_conf, 3),
        "requires_manual_review": final_conf < 0.85
    }
