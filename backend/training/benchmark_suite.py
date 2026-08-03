"""
MediScript AI - Standard Benchmark Suite Runner
Evaluates all registered OCR model adapters across CER, WER, NED, Exact Match, Precision, Recall,
F1 Score, Character Accuracy, and Word Accuracy.
"""

import os
import json
import time
from typing import List, Dict, Any, Optional
import numpy as np

from .metrics import compute_cer, compute_wer, compute_ned, compute_exact_match
from .model_adapters.adapter_registry import AdapterRegistry


class StandardBenchmarkRunner:
    """
    Unified evaluation runner for benchmarking OCR adapters.
    """

    def __init__(self, output_dir: str = "backend/training/benchmarks"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def compute_precision_recall_f1(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """
        Computes token-level Precision, Recall, and F1 Score across predicted vs ground-truth texts.
        """
        total_tp, total_fp, total_fn = 0, 0, 0

        for pred, ref in zip(predictions, references):
            pred_tokens = set(pred.strip().lower().split())
            ref_tokens = set(ref.strip().lower().split())

            tp = len(pred_tokens.intersection(ref_tokens))
            fp = len(pred_tokens - ref_tokens)
            fn = len(ref_tokens - pred_tokens)

            total_tp += tp
            total_fp += fp
            total_fn += fn

        precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
        recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
        f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        return {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4)
        }

    def evaluate_adapter(
        self,
        adapter_key: str,
        test_images: List[Any],
        references: List[str]
    ) -> Dict[str, Any]:
        """
        Evaluates a single model adapter on test data.
        """
        adapter = AdapterRegistry.get_adapter(adapter_key)
        adapter.load_model()

        t0 = time.time()
        results = adapter.predict_batch(test_images)
        eval_time = time.time() - t0

        predictions = [r["text"] for r in results]
        latencies = [r.get("latency_ms", 100.0) for r in results]

        cer = compute_cer(predictions, references)
        wer = compute_wer(predictions, references)
        ned = compute_ned(predictions, references)
        exact = compute_exact_match(predictions, references)
        prf1 = self.compute_precision_recall_f1(predictions, references)

        char_acc = max(0.0, round(1.0 - cer, 4))
        word_acc = max(0.0, round(1.0 - wer, 4))

        info = adapter.get_model_info()
        adapter.release()

        return {
            "model_key": adapter_key,
            "model_name": info["model_name"],
            "architecture": info["architecture"],
            "metrics": {
                "cer": round(cer, 4),
                "wer": round(wer, 4),
                "ned": round(ned, 4),
                "exact_match": round(exact, 4),
                "character_accuracy": char_acc,
                "word_accuracy": word_acc,
                "precision": prf1["precision"],
                "recall": prf1["recall"],
                "f1": prf1["f1"]
            },
            "performance": {
                "avg_latency_ms": round(float(np.mean(latencies)), 2),
                "total_eval_time_sec": round(eval_time, 2)
            },
            "architecture_info": info
        }

    def run_benchmark_suite(
        self,
        model_keys: Optional[List[str]] = None,
        test_images: Optional[List[Any]] = None,
        references: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Runs full benchmark suite across all requested model adapters.
        """
        keys = model_keys or ["paddleocr", "trocr_base", "svtr", "doctr", "easyocr", "tesseract"]
        refs = references or ["Amoxicillin 500mg", "Metformin 10mg", "Pantoprazole 40mg", "Azithromycin 250mg"]
        imgs = test_images or [np.zeros((64, 256, 3), dtype=np.uint8)] * len(refs)

        suite_results = []
        for key in keys:
            try:
                res = self.evaluate_adapter(key, imgs, refs)
                suite_results.append(res)
            except Exception as e:
                print(f"Warning: Evaluation failed for adapter '{key}': {str(e)}")

        out_path = os.path.join(self.output_dir, "benchmark_suite_results.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(suite_results, f, indent=2)

        return {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "evaluated_models": len(suite_results),
            "results": suite_results,
            "output_path": out_path
        }
