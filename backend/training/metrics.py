"""
MediScript AI - OCR Evaluation Metrics
Production-grade implementation of CER, WER, NED, Exact Match, and Character Confusion Matrix analysis.
"""

from typing import List, Dict, Any, Tuple
from collections import Counter, defaultdict
import numpy as np


def levenshtein_distance(seq1: str, seq2: str) -> int:
    """
    Computes Levenshtein edit distance between two sequences (strings or word lists).
    """
    m, n = len(seq1), len(seq2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if seq1[i - 1] == seq2[j - 1]:
                cost = 0
            else:
                cost = 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,      # Deletion
                dp[i][j - 1] + 1,      # Insertion
                dp[i - 1][j - 1] + cost # Substitution
            )

    return dp[m][n]


def compute_cer(predictions: List[str], references: List[str]) -> float:
    """
    Computes Character Error Rate (CER).
    CER = Sum(EditDistance(pred_i, ref_i)) / Sum(Len(ref_i))
    """
    if not predictions or not references or len(predictions) != len(references):
        raise ValueError("Predictions and references must be non-empty lists of matching length.")

    total_dist = 0
    total_chars = 0

    for pred, ref in zip(predictions, references):
        dist = levenshtein_distance(pred, ref)
        total_dist += dist
        total_chars += len(ref)

    if total_chars == 0:
        return 0.0

    return float(total_dist) / float(total_chars)


def compute_wer(predictions: List[str], references: List[str]) -> float:
    """
    Computes Word Error Rate (WER).
    WER = Sum(WordEditDistance(pred_words_i, ref_words_i)) / Sum(Len(ref_words_i))
    """
    if not predictions or not references or len(predictions) != len(references):
        raise ValueError("Predictions and references must be non-empty lists of matching length.")

    total_dist = 0
    total_words = 0

    for pred, ref in zip(predictions, references):
        pred_words = pred.strip().split()
        ref_words = ref.strip().split()

        dist = levenshtein_distance(pred_words, ref_words)
        total_dist += dist
        total_words += len(ref_words)

    if total_words == 0:
        return 0.0

    return float(total_dist) / float(total_words)


def compute_ned(predictions: List[str], references: List[str]) -> float:
    """
    Computes Normalized Edit Distance (NED).
    NED = Average(1 - EditDistance(pred_i, ref_i) / max(len(pred_i), len(ref_i)))
    """
    if not predictions or not references or len(predictions) != len(references):
        raise ValueError("Predictions and references must be non-empty lists of matching length.")

    ned_scores = []
    for pred, ref in zip(predictions, references):
        max_len = max(len(pred), len(ref))
        if max_len == 0:
            ned_scores.append(1.0)
            continue
        dist = levenshtein_distance(pred, ref)
        score = 1.0 - (dist / max_len)
        ned_scores.append(max(0.0, score))

    return float(np.mean(ned_scores))


def compute_exact_match(predictions: List[str], references: List[str]) -> float:
    """
    Computes Exact Match Accuracy (ExactMatchRate).
    Matches predictions against references after strip & lower normalization.
    """
    if not predictions or not references or len(predictions) != len(references):
        raise ValueError("Predictions and references must be non-empty lists of matching length.")

    matches = 0
    for pred, ref in zip(predictions, references):
        if pred.strip().lower() == ref.strip().lower():
            matches += 1

    return float(matches) / float(len(references))


def compute_confusion_matrix(predictions: List[str], references: List[str], top_k: int = 10) -> Dict[str, Any]:
    """
    Analyzes alignment error operations (substitutions, insertions, deletions)
    and returns top confused character pairs.
    """
    confusion = Counter()
    deletions = Counter()
    insertions = Counter()

    for pred, ref in zip(predictions, references):
        m, n = len(ref), len(pred)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        ops = [[""] * (n + 1) for _ in range(m + 1)]

        for i in range(m + 1):
            dp[i][0] = i
            ops[i][0] = "D"
        for j in range(n + 1):
            dp[0][j] = j
            ops[0][j] = "I"

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if ref[i - 1] == pred[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                    ops[i][j] = "M"
                else:
                    sub = dp[i - 1][j - 1] + 1
                    ins = dp[i][j - 1] + 1
                    dele = dp[i - 1][j] + 1

                    min_val = min(sub, ins, dele)
                    dp[i][j] = min_val
                    if min_val == sub:
                        ops[i][j] = "S"
                    elif min_val == ins:
                        ops[i][j] = "I"
                    else:
                        ops[i][j] = "D"

        # Traceback
        i, j = m, n
        while i > 0 or j > 0:
            if i > 0 and j > 0 and ref[i - 1] == pred[j - 1]:
                i -= 1
                j -= 1
            elif i > 0 and j > 0 and ops[i][j] == "S":
                confusion[(ref[i - 1], pred[j - 1])] += 1
                i -= 1
                j -= 1
            elif j > 0 and ops[i][j] == "I":
                insertions[pred[j - 1]] += 1
                j -= 1
            elif i > 0 and ops[i][j] == "D":
                deletions[ref[i - 1]] += 1
                i -= 1

    top_confusions = [
        {"expected": char_ref, "predicted": char_pred, "count": count}
        for (char_ref, char_pred), count in confusion.most_common(top_k)
    ]

    return {
        "top_character_confusions": top_confusions,
        "top_deletions": dict(deletions.most_common(top_k)),
        "top_insertions": dict(insertions.most_common(top_k))
    }


def evaluate_all_metrics(predictions: List[str], references: List[str]) -> Dict[str, Any]:
    """
    Computes all standard OCR metrics in a single function call.
    """
    cer = compute_cer(predictions, references)
    wer = compute_wer(predictions, references)
    ned = compute_ned(predictions, references)
    exact_match = compute_exact_match(predictions, references)
    confusion = compute_confusion_matrix(predictions, references)

    return {
        "cer": cer,
        "wer": wer,
        "ned": ned,
        "exact_match": exact_match,
        "confusion_analysis": confusion
    }
