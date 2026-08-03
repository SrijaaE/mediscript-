"""
MediScript AI - Automated Research Report Generator
Synthesizes publication-ready Markdown research papers and summary reports.
"""

import os
import json
import time
from typing import Dict, Any, Optional


class ReportGenerator:
    """
    Synthesizes Markdown research reports from experiment logs, metrics, and benchmarks.
    """

    def __init__(self, output_dir: str = "backend/training/reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_experiment_report(
        self,
        exp_id: str,
        config: Dict[str, Any],
        metrics: Dict[str, Any],
        error_analysis: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generates comprehensive experiment_report.md."""
        m = metrics.get("metrics", metrics)
        cer = m.get("cer", m.get("val_cer", 0.0))
        wer = m.get("wer", m.get("val_wer", 0.0))
        ned = m.get("ned", 0.0)
        exact = m.get("exact_match", m.get("val_exact_match", 0.0))

        content = f"""# MediScript AI: Research Experiment Report ({exp_id})

**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}  
**Model Architecture:** {config.get('model_type', 'paddleocr').upper()}  
**Dataset Version:** {config.get('dataset_name', 'Synthetic_v1')}  

---

## 1. System Configuration & Hyperparameters

| Hyperparameter | Value |
| :--- | :--- |
| **Model Type** | `{config.get('model_type', 'paddleocr')}` |
| **Learning Rate** | `{config.get('learning_rate', 5e-4)}` |
| **Optimizer** | `{config.get('optimizer_name', 'adamw')}` |
| **Scheduler** | `{config.get('scheduler_name', 'cosine')}` |
| **Batch Size** | `{config.get('batch_size', 16)}` |
| **Epochs Trained** | `{config.get('epochs', 20)}` |

---

## 2. Empirical Performance Metrics

* **Character Error Rate (CER):** `{cer * 100:.2f}%`
* **Word Error Rate (WER):** `{wer * 100:.2f}%`
* **Normalized Edit Distance (NED):** `{ned * 100:.2f}%`
* **Exact Match Accuracy:** `{exact * 100:.2f}%`

---

## 3. Error Analysis Summary

"""

        if error_analysis:
            err_cats = error_analysis.get("error_categories", {})
            content += "### Error Taxonomy Breakdown\n\n"
            content += "| Failure Mode Category | Count |\n| :--- | :--- |\n"
            for k, v in err_cats.items():
                content += f"| **{k}** | {v} |\n"

            content += "\n### Top Character Substitutions\n\n"
            conf = error_analysis.get("character_confusion", {}).get("top_character_confusions", [])
            for c in conf[:5]:
                content += f"* Expected `' {c.get('expected')} '` $\\rightarrow$ Predicted `' {c.get('predicted')} '` (Count: {c.get('count')})\n"

        content += """

---

## 4. Architectural Recommendations & Future Directions

1. **Vision Encoder Scaling:** Transition from lightweight SVTR-LCNet to full Vision Transformers (TrOCR-large) for cursive text segmentation.
2. **Domain Augmentation:** Increase contrast limit variation on heavily smudged ink prescriptions.
"""

        filepath = os.path.join(self.output_dir, f"{exp_id}_experiment_report.md")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath
