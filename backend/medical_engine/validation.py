import json
from pathlib import Path
from rapidfuzz import process, fuzz
from typing import List, Dict, Any

from .alias_normalizer import AliasNormalizer
from .entity_classifier import EntityClassifier

# Global Database and Normalizer
alias_normalizer = AliasNormalizer()
DRUG_DB_FILE = Path(__file__).parent.parent / "database" / "medical_knowledge_base.json"

KNOWLEDGE_BASE = {}
DRUG_CHOICES = []

try:
    with open(DRUG_DB_FILE, "r", encoding="utf-8") as f:
        KNOWLEDGE_BASE = json.load(f)
        for key, data in KNOWLEDGE_BASE.items():
            generic = data.get("generic_name")
            if generic:
                DRUG_CHOICES.append(generic)
except FileNotFoundError:
    DRUG_CHOICES = ["Paracetamol", "Amoxicillin", "Ibuprofen"]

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
            db_entry = KNOWLEDGE_BASE.get(candidate.lower())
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
        # Usually, exact match is enough.
        return ranked_results

    # 2. Fuzzy Cascade
    scorers = [
        ("Token Set Ratio", fuzz.token_set_ratio),
        ("Token Sort Ratio", fuzz.token_sort_ratio),
        ("WRatio", fuzz.WRatio)
    ]
    
    # Store all matches from scorers
    for name, scorer in scorers:
        result = process.extractOne(query=ocr_text, choices=DRUG_CHOICES, scorer=scorer)
        if result:
            matched_drug, score, _ = result
            if score >= 60.0:  # Only consider plausible fuzzy matches
                add_result(matched_drug, score / 100.0, f"Matched via {name}")
                
    # 3. Fallback fuzz.ratio (length penalty)
    result = process.extractOne(query=ocr_text, choices=DRUG_CHOICES, scorer=fuzz.ratio)
    if result:
        matched_drug, score, _ = result
        if score >= 60.0:
            add_result(matched_drug, score / 100.0, "Fallback fuzz.ratio match")
            
    # Sort by score descending
    ranked_results.sort(key=lambda x: x["score"], reverse=True)
    
    return ranked_results
