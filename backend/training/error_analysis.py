"""
MediScript AI - Error Analysis Engine
Categorizes OCR prediction failures: Missing Character, Inserted Character, Merged/Split Tokens,
Wrong Medicine, Wrong Strength, and Wrong Unit.
"""

from typing import List, Dict, Any, Tuple, Optional
from collections import Counter, defaultdict
from .metrics import levenshtein_distance, compute_confusion_matrix


class ErrorAnalysisEngine:
    """
    In-depth diagnostic tool for categorizing and quantifying OCR model prediction errors.
    """

    CATEGORIES = [
        "EXACT_MATCH",
        "MISSING_CHARACTER",
        "INSERTED_CHARACTER",
        "MERGED_TOKENS",
        "SPLIT_TOKENS",
        "WRONG_MEDICINE",
        "WRONG_STRENGTH",
        "WRONG_UNIT"
    ]

    def categorize_error(self, pred: str, ref: str) -> str:
        """Categorizes a single prediction-reference pair into clinical error taxonomy."""
        p_clean = pred.strip().lower()
        r_clean = ref.strip().lower()

        if p_clean == r_clean:
            return "EXACT_MATCH"

        p_words = p_clean.split()
        r_words = r_clean.split()

        # Token length differences
        if len(p_words) < len(r_words):
            return "MERGED_TOKENS"
        elif len(p_words) > len(r_words):
            return "SPLIT_TOKENS"

        # Check strength/unit mismatches (e.g. 500mg vs 250mg)
        import re
        p_nums = re.findall(r'\d+', p_clean)
        r_nums = re.findall(r'\d+', r_clean)
        if p_nums != r_nums and p_nums and r_nums:
            return "WRONG_STRENGTH"

        units = ["mg", "ml", "g", "mcg", "tab", "cap"]
        p_units = [u for u in units if u in p_clean]
        r_units = [u for u in units if u in r_clean]
        if p_units != r_units and p_units and r_units:
            return "WRONG_UNIT"

        # Character level length comparison
        if len(p_clean) < len(r_clean):
            return "MISSING_CHARACTER"
        elif len(p_clean) > len(r_clean):
            return "INSERTED_CHARACTER"

        return "WRONG_MEDICINE"

    def analyze(self, predictions: List[str], references: List[str], confidences: Optional[List[float]] = None) -> Dict[str, Any]:
        """
        Runs comprehensive error analysis across dataset predictions.
        """
        if len(predictions) != len(references):
            raise ValueError("Predictions and references length mismatch.")

        category_counts = Counter()
        failures = []
        word_confusions = Counter()

        for idx, (pred, ref) in enumerate(zip(predictions, references)):
            cat = self.categorize_error(pred, ref)
            category_counts[cat] += 1

            if cat != "EXACT_MATCH":
                dist = levenshtein_distance(pred, ref)
                conf = confidences[idx] if confidences and idx < len(confidences) else 0.5
                failures.append({
                    "index": idx,
                    "reference": ref,
                    "prediction": pred,
                    "category": cat,
                    "edit_distance": dist,
                    "confidence": conf
                })
                word_confusions[(ref, pred)] += 1

        # Sort worst predictions by edit distance descending
        worst_predictions = sorted(failures, key=lambda x: x["edit_distance"], reverse=True)[:10]

        top_word_errors = [
            {"reference": r, "prediction": p, "count": c}
            for (r, p), c in word_confusions.most_common(10)
        ]

        char_confusion = compute_confusion_matrix(predictions, references)

        return {
            "total_samples": len(predictions),
            "exact_matches": category_counts["EXACT_MATCH"],
            "accuracy_ratio": round(category_counts["EXACT_MATCH"] / float(len(predictions)), 4) if predictions else 0.0,
            "error_categories": dict(category_counts),
            "worst_predictions": worst_predictions,
            "top_word_errors": top_word_errors,
            "character_confusion": char_confusion
        }
