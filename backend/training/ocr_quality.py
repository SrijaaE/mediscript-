"""
MediScript AI - OCR Quality Evaluator & Clinical Error Taxonomy Engine
Categorizes error modes into character level (substitutions, insertions, deletions, merged/split tokens)
and clinical field level (medicine, dosage, unit, frequency, route).
"""

import re
from typing import List, Dict, Any, Tuple
from collections import Counter
from .error_analysis import ErrorAnalysisEngine
from .metrics import compute_confusion_matrix


class OCRQualityEvaluator:
    """
    Evaluates OCR quality across character, word, and clinical entity domains.
    """

    UNITS = ["mg", "ml", "g", "mcg", "tab", "cap", "iu", "pills"]
    FREQUENCIES = ["bid", "tid", "qid", "qd", "od", "hs", "prn", "1-0-1", "1-1-1", "0-1-0", "1-0-0", "0-0-1"]
    ROUTES = ["oral", "po", "topical", "iv", "im", "sublingual", "ophthalmic"]

    def __init__(self):
        self.error_analyzer = ErrorAnalysisEngine()

    def _extract_clinical_entities(self, text: str) -> Dict[str, List[str]]:
        t_clean = text.lower().strip()
        dosages = re.findall(r'\d+\s*(?:mg|ml|g|mcg|tab|cap)?', t_clean)
        units_found = [u for u in self.UNITS if u in t_clean]
        freqs_found = [f for f in self.FREQUENCIES if f in t_clean]
        routes_found = [r for r in self.ROUTES if r in t_clean]

        return {
            "dosages": dosages,
            "units": units_found,
            "frequencies": freqs_found,
            "routes": routes_found
        }

    def evaluate_quality(self, predictions: List[str], references: List[str]) -> Dict[str, Any]:
        """
        Runs comprehensive OCR quality analysis on predictions vs ground truth references.
        """
        base_analysis = self.error_analyzer.analyze(predictions, references)

        field_errors = {
            "medicine_name_errors": 0,
            "dosage_errors": 0,
            "unit_errors": 0,
            "frequency_errors": 0,
            "route_errors": 0
        }

        for pred, ref in zip(predictions, references):
            p_ent = self._extract_clinical_entities(pred)
            r_ent = self._extract_clinical_entities(ref)

            if pred.strip().lower() != ref.strip().lower():
                field_errors["medicine_name_errors"] += 1

            if p_ent["dosages"] != r_ent["dosages"]:
                field_errors["dosage_errors"] += 1
            if p_ent["units"] != r_ent["units"]:
                field_errors["unit_errors"] += 1
            if p_ent["frequencies"] != r_ent["frequencies"]:
                field_errors["frequency_errors"] += 1
            if p_ent["routes"] != r_ent["routes"]:
                field_errors["route_errors"] += 1

        confusion_stats = compute_confusion_matrix(predictions, references)

        return {
            "error_categories": base_analysis["error_categories"],
            "clinical_field_errors": field_errors,
            "confusion_statistics": confusion_stats,
            "quality_score": round(base_analysis["accuracy_ratio"] * 100.0, 2)
        }
