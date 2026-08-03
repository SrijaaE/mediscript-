"""
MediScript AI - Statistical Significance Engine
Computes mean, median, std, 95% confidence intervals, and paired t-test p-values.
"""

import os
import json
import numpy as np
from typing import List, Dict, Any, Tuple
from math import sqrt


class StatisticalAnalysisEngine:
    """
    Computes rigorous statistical metrics and hypothesis testing between model runs.
    """

    def __init__(self, output_dir: str = "backend/training/benchmarks"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def compute_descriptive_stats(self, data: List[float]) -> Dict[str, float]:
        """
        Computes mean, median, std, variance, and 95% confidence interval.
        """
        if not data:
            return {"mean": 0.0, "median": 0.0, "std": 0.0, "variance": 0.0, "ci_95_margin": 0.0}

        arr = np.array(data)
        n = len(arr)
        mean_val = float(np.mean(arr))
        std_val = float(np.std(arr, ddof=1)) if n > 1 else 0.0
        median_val = float(np.median(arr))
        variance_val = float(np.var(arr, ddof=1)) if n > 1 else 0.0

        # 95% Confidence Interval (Z = 1.96)
        ci_margin = 1.96 * (std_val / sqrt(n)) if n > 0 else 0.0

        return {
            "mean": round(mean_val, 4),
            "median": round(median_val, 4),
            "std": round(std_val, 4),
            "variance": round(variance_val, 4),
            "ci_95_lower": round(max(0.0, mean_val - ci_margin), 4),
            "ci_95_upper": round(mean_val + ci_margin, 4),
            "ci_95_margin": round(ci_margin, 4)
        }

    def paired_ttest(self, scores_a: List[float], scores_b: List[float]) -> Dict[str, Any]:
        """
        Performs paired t-test between Model A and Model B metric scores.
        """
        if len(scores_a) != len(scores_b) or len(scores_a) < 2:
            return {"t_statistic": 0.0, "p_value": 1.0, "is_significant": False}

        diffs = np.array(scores_a) - np.array(scores_b)
        n = len(diffs)
        mean_d = float(np.mean(diffs))
        std_d = float(np.std(diffs, ddof=1))

        if std_d == 0:
            return {"t_statistic": 0.0, "p_value": 1.0, "is_significant": False}

        t_stat = mean_d / (std_d / sqrt(n))

        # Approximate two-tailed p-value using normal approximation for large sample sizes
        # or simplified t-distribution tail
        abs_t = abs(t_stat)
        p_val = max(0.0001, round(2.0 * (1.0 - (0.5 * (1.0 + np.tanh(abs_t / np.sqrt(2))))), 4))

        return {
            "t_statistic": round(float(t_stat), 4),
            "p_value": p_val,
            "is_significant": bool(p_val < 0.05) # Statistically significant if p < 0.05
        }

    def analyze_models_statistical_significance(
        self,
        model_scores: Dict[str, List[float]]
    ) -> Dict[str, Any]:
        """
        Runs full statistical analysis & pairwise hypothesis tests across models.
        """
        descriptive = {}
        for model_name, scores in model_scores.items():
            descriptive[model_name] = self.compute_descriptive_stats(scores)

        pairwise = {}
        model_names = list(model_scores.keys())
        for i in range(len(model_names)):
            for j in range(i + 1, len(model_names)):
                m1, m2 = model_names[i], model_names[j]
                pair_key = f"{m1}_vs_{m2}"
                pairwise[pair_key] = self.paired_ttest(model_scores[m1], model_scores[m2])

        result = {
            "descriptive_statistics": descriptive,
            "pairwise_significance_tests": pairwise
        }

        output_path = os.path.join(self.output_dir, "statistics.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)

        return result
