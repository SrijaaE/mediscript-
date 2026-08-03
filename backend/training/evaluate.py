"""
MediScript AI - OCR Model Evaluation Runner
Evaluates OCR models across test splits, computes CER/WER/NED/Exact Match, and exports JSON reports.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
import numpy as np

from .dataset import PrescriptionDataset, DatasetConfig
from .metrics import evaluate_all_metrics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OCREvaluator")


class OCREvaluator:
    """
    Standardized evaluator for OCR models and pipelines.
    """

    def __init__(self, output_dir: str = "backend/training/reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def evaluate_predictions(
        self,
        predictions: List[str],
        references: List[str],
        model_name: str = "ocr_model",
        dataset_name: str = "test_set"
    ) -> Dict[str, Any]:
        """
        Calculates all evaluation metrics for predicted vs reference text lists.
        """
        logger.info(f"Evaluating {len(predictions)} samples for model '{model_name}' on '{dataset_name}'...")

        metrics = evaluate_all_metrics(predictions, references)

        report = {
            "model_name": model_name,
            "dataset_name": dataset_name,
            "sample_count": len(predictions),
            "metrics": {
                "cer": round(metrics["cer"], 4),
                "wer": round(metrics["wer"], 4),
                "ned": round(metrics["ned"], 4),
                "exact_match": round(metrics["exact_match"], 4)
            },
            "confusion_analysis": metrics["confusion_analysis"]
        }

        # Export report JSON
        report_filename = f"{model_name}_{dataset_name}_report.json"
        report_path = os.path.join(self.output_dir, report_filename)

        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        logger.info(f"Evaluation completed. Report written to: {report_path}")
        self.print_summary_table(report)

        return report

    def print_summary_table(self, report: Dict[str, Any]):
        """Prints formatted summary table to console."""
        m = report["metrics"]
        print("\n" + "=" * 60)
        print(f" OCR EVALUATION REPORT | Model: {report['model_name']} | Data: {report['dataset_name']}")
        print("=" * 60)
        print(f" Samples Evaluated      : {report['sample_count']}")
        print(f" Character Error Rate   : {m['cer'] * 100:.2f}% (CER)")
        print(f" Word Error Rate        : {m['wer'] * 100:.2f}% (WER)")
        print(f" Normalized Edit Dist   : {m['ned'] * 100:.2f}% (NED)")
        print(f" Exact Match Accuracy   : {m['exact_match'] * 100:.2f}%")
        print("-" * 60)
        print(" Top Character Confusions:")
        for conf in report["confusion_analysis"].get("top_character_confusions", [])[:5]:
            print(f"   Ref: '{conf['expected']}' -> Pred: '{conf['predicted']}' (Count: {conf['count']})")
        print("=" * 60 + "\n")


def run_evaluation_cli(
    dataset_dir: str = "datasets/synthetic_prescription_dataset",
    model_name: str = "paddleocr_v4"
):
    """CLI runner function for stand-alone evaluation."""
    config = DatasetConfig(dataset_dir=dataset_dir)
    dataset = PrescriptionDataset(config)

    references = [str(dataset.df.iloc[i]["text"]) for i in range(len(dataset))]

    # Simulate predictions for demo evaluation
    predictions = []
    for ref in references:
        if np.random.random() < 0.25:
            predictions.append(ref)
        else:
            # Inject realistic OCR typos
            predictions.append(ref.replace("a", "o").replace("1", "l"))

    evaluator = OCREvaluator()
    evaluator.evaluate_predictions(predictions, references, model_name=model_name)


if __name__ == "__main__":
    run_evaluation_cli()
