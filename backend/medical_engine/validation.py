from rapidfuzz import process, fuzz
from typing import List, Dict, Any

from .alias_normalizer import AliasNormalizer
from .entity_classifier import EntityClassifier
from .knowledge_base_service import KnowledgeBaseService
from config import config

# Global Database and Normalizer
alias_normalizer = AliasNormalizer()
kb_service = KnowledgeBaseService()

def validate_and_rank_candidates(ocr_text: str) -> List[Dict[str, Any]]:
    """
    Intelligent RapidFuzz Cascade with multi-stage ranking.
    Returns a ranked list of dictionaries: 
    [{"candidate": str, "score": float, "reason": str, "rxnorm_id": str, "is_alias_used": bool}, ...]
    """
    if not EntityClassifier.is_plausible_medicine(ocr_text):
        return []

    ranked_results = []
    seen_candidates = set()
    
    def add_result(candidate: str, score: float, reason: str, alias_used: bool = False):
        if candidate not in seen_candidates:
            # RxNorm Verification Layer
            rxnorm = ""
            db_entry = kb_service.get_drug(candidate)
            if db_entry:
                rxnorm = db_entry.get("rxnorm_id", "")
                
            ranked_results.append({
                "candidate": candidate,
                "score": score,
                "reason": reason,
                "rxnorm_id": rxnorm,
                "is_alias_used": alias_used
            })
            seen_candidates.add(candidate)

    # 1. Alias & Exact Match Normalization (O(1))
    normalized_drug = alias_normalizer.normalize(ocr_text)
    if normalized_drug:
        add_result(normalized_drug, 1.0, "Exact dictionary/alias match", alias_used=True)
        # If we got a 100% exact match, we can return early or keep looking for lower ranks.
        return ranked_results[:config.MAX_RANKED_CANDIDATES]

    # 2. Fuzzy Cascade across ALL Surface Forms
    surface_forms = kb_service.get_surface_forms()
    
    # RapidFuzz v3 defaults to case-sensitive matching if processor is not specified.
    # Since surface_forms are UPPERCASE, we must convert query to uppercase.
    ocr_text_upper = ocr_text.upper()
    
    scorers = [
        ("Token Set Ratio", fuzz.token_set_ratio),
        ("Token Sort Ratio", fuzz.token_sort_ratio),
        ("WRatio", fuzz.WRatio)
    ]
    
    # Store all matches from scorers
    for name, scorer in scorers:
        # RapidFuzz returns (matched_surface_form, score, index)
        # We must resolve the surface form back to the generic name
        result = process.extractOne(query=ocr_text_upper, choices=surface_forms, scorer=scorer)
        if result:
            matched_surface_form, score, _ = result
            if score >= config.RAPIDFUZZ_MIN_SCORE:
                canonical_generic = kb_service.resolve_surface_form(matched_surface_form)
                if canonical_generic:
                    add_result(canonical_generic, score / 100.0, f"Matched via {name} (Surface Form: {matched_surface_form})")
                
    # 3. Fallback fuzz.ratio (length penalty)
    result = process.extractOne(query=ocr_text_upper, choices=surface_forms, scorer=fuzz.ratio)
    if result:
        matched_surface_form, score, _ = result
        if score >= config.RAPIDFUZZ_MIN_SCORE:
            canonical_generic = kb_service.resolve_surface_form(matched_surface_form)
            if canonical_generic:
                add_result(canonical_generic, score / 100.0, f"Fallback fuzz.ratio match (Surface Form: {matched_surface_form})")
            
    # Sort by score descending
    ranked_results.sort(key=lambda x: x["score"], reverse=True)
    
    # Return Top-N as configured
    return ranked_results[:config.MAX_RANKED_CANDIDATES]
