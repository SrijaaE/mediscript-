"""
MediScript AI - Failure Analysis Engine & Failure Gallery Generator
Identifies hardest prescriptions, worst predictions, worst medicines, low confidence predictions,
and generates an interactive failure_gallery/ index.
"""

import os
import json
import time
from typing import List, Dict, Any, Optional
from .metrics import levenshtein_distance


class FailureAnalysisEngine:
    """
    Automated failure mode identification and failure gallery generator.
    """

    def __init__(self, output_dir: str = "backend/training/reports/failure_gallery"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def extract_failure_cases(
        self,
        predictions: List[str],
        references: List[str],
        image_paths: Optional[List[str]] = None,
        confidences: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Extracts worst predictions, hardest prescriptions, and lowest confidence items.
        """
        failures = []
        medicine_failure_counter = {}

        for idx, (pred, ref) in enumerate(zip(predictions, references)):
            p_clean = pred.strip()
            r_clean = ref.strip()

            if p_clean.lower() != r_clean.lower():
                dist = levenshtein_distance(p_clean, r_clean)
                img_path = image_paths[idx] if image_paths and idx < len(image_paths) else f"sample_{idx}.png"
                conf = confidences[idx] if confidences and idx < len(confidences) else 0.50

                med_name = r_clean.split()[0] if r_clean else "Unknown"
                medicine_failure_counter[med_name] = medicine_failure_counter.get(med_name, 0) + 1

                failures.append({
                    "sample_index": idx,
                    "image_path": img_path,
                    "prediction": p_clean,
                    "ground_truth": r_clean,
                    "edit_distance": dist,
                    "confidence": round(conf, 4),
                    "error_severity": "HIGH" if dist > 5 else "MEDIUM"
                })

        # Sort failure types
        worst_images = sorted(failures, key=lambda x: x["edit_distance"], reverse=True)[:10]
        worst_confidence = sorted(failures, key=lambda x: x["confidence"])[:10]

        worst_medicines = [
            {"medicine": med, "failure_count": count}
            for med, count in sorted(medicine_failure_counter.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

        gallery_data = {
            "total_failures": len(failures),
            "worst_predictions": worst_images,
            "worst_confidence_cases": worst_confidence,
            "worst_medicines": worst_medicines
        }

        # Save failure_gallery.json
        json_path = os.path.join(self.output_dir, "failure_gallery.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(gallery_data, f, indent=2)

        # Generate HTML Gallery Index
        self.generate_html_gallery(gallery_data)

        return gallery_data

    def generate_html_gallery(self, gallery_data: Dict[str, Any]):
        """Generates interactive failure_gallery_index.html."""
        html_path = os.path.join(self.output_dir, "failure_gallery_index.html")

        rows = ""
        for item in gallery_data.get("worst_predictions", []):
            rows += f"""
            <tr>
                <td><code>#{item['sample_index']}</code></td>
                <td><strong class="text-danger">{item['ground_truth']}</strong></td>
                <td><code>{item['prediction']}</code></td>
                <td><span class="badge bg-danger">Distance: {item['edit_distance']}</span></td>
                <td>{(item['confidence'] * 100):.1f}%</td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>MediScript AI - OCR Failure Gallery</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light p-4">
    <div class="container bg-white p-4 rounded shadow">
        <h2>OCR Diagnostic Failure Gallery</h2>
        <p class="text-muted">Total Failure Cases Analyzed: <strong>{gallery_data.get('total_failures', 0)}</strong></p>
        <hr>
        <h4>Hardest Prescriptions & Worst Predictions</h4>
        <table class="table table-bordered">
            <thead class="table-dark">
                <tr>
                    <th>Sample ID</th>
                    <th>Ground Truth</th>
                    <th>OCR Prediction</th>
                    <th>Edit Distance</th>
                    <th>Confidence</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </div>
</body>
</html>
"""
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
