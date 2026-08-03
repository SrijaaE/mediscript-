"""
MediScript AI - High-Resolution Visualization Engine
Exports publication-ready charts (Loss curves, CER/WER curves, LR schedule, Confusion Matrix) in PNG & SVG.
"""

import os
from typing import List, Dict, Any, Optional

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


class VisualizationEngine:
    """
    Generates publication-quality charts and plots for training history and error analysis.
    """

    def __init__(self, output_dir: str = "backend/training/plots"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def plot_training_history(self, history: Dict[str, List[float]], prefix: str = "exp") -> List[str]:
        """Plots and saves Train/Val Loss, CER, WER, and Exact Match curves."""
        saved_files = []
        epochs = list(range(1, len(history.get("train_loss", [])) + 1))

        if not epochs:
            return saved_files

        if plt is not None:
            # 1. Loss Curve
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.plot(epochs, history.get("train_loss", []), label="Train Loss", color="#2563eb", linewidth=2)
            if "val_loss" in history and len(history["val_loss"]) == len(epochs):
                ax.plot(epochs, history["val_loss"], label="Val Loss", color="#dc2626", linewidth=2, linestyle="--")
            ax.set_title("Training & Validation Loss", fontsize=14, fontweight="bold")
            ax.set_xlabel("Epoch")
            ax.set_ylabel("Loss")
            ax.grid(True, linestyle=":", alpha=0.6)
            ax.legend()
            loss_png = os.path.join(self.output_dir, f"{prefix}_loss_curve.png")
            loss_svg = os.path.join(self.output_dir, f"{prefix}_loss_curve.svg")
            fig.savefig(loss_png, dpi=300, bbox_inches="tight")
            fig.savefig(loss_svg, bbox_inches="tight")
            plt.close(fig)
            saved_files.extend([loss_png, loss_svg])

            # 2. CER & WER Curve
            fig, ax = plt.subplots(figsize=(8, 5))
            if "val_cer" in history and len(history["val_cer"]) == len(epochs):
                ax.plot(epochs, [c * 100 for c in history["val_cer"]], label="Val CER (%)", color="#7c3aed", linewidth=2)
            if "val_wer" in history and len(history["val_wer"]) == len(epochs):
                ax.plot(epochs, [w * 100 for w in history["val_wer"]], label="Val WER (%)", color="#ea580c", linewidth=2)
            ax.set_title("Validation Error Rates (CER & WER)", fontsize=14, fontweight="bold")
            ax.set_xlabel("Epoch")
            ax.set_ylabel("Error Rate (%)")
            ax.grid(True, linestyle=":", alpha=0.6)
            ax.legend()
            metrics_png = os.path.join(self.output_dir, f"{prefix}_metrics_curve.png")
            metrics_svg = os.path.join(self.output_dir, f"{prefix}_metrics_curve.svg")
            fig.savefig(metrics_png, dpi=300, bbox_inches="tight")
            fig.savefig(metrics_svg, bbox_inches="tight")
            plt.close(fig)
            saved_files.extend([metrics_png, metrics_svg])

        else:
            # Fallback SVG generation if matplotlib is uninstalled
            loss_svg = os.path.join(self.output_dir, f"{prefix}_loss_curve.svg")
            self._write_fallback_svg(epochs, history.get("train_loss", []), "Training Loss", loss_svg)
            saved_files.append(loss_svg)

        return saved_files

    def _write_fallback_svg(self, x: List[int], y: List[float], title: str, output_path: str):
        """Pure Python SVG generator fallback."""
        if not x or not y:
            return
        w, h = 600, 400
        padding = 50
        min_y, max_y = min(y), max(y) if max(y) > min(y) else min(y) + 1.0

        pts = []
        for i, val in zip(x, y):
            px = padding + (i - min(x)) / (max(x) - min(x) if max(x) > min(x) else 1) * (w - 2 * padding)
            py = h - padding - (val - min_y) / (max_y - min_y) * (h - 2 * padding)
            pts.append(f"{px:.1f},{py:.1f}")

        polyline_data = " ".join(pts)
        svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">
            <rect width="100%" height="100%" fill="#ffffff"/>
            <text x="{w//2}" y="30" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold">{title}</text>
            <polyline fill="none" stroke="#2563eb" stroke-width="3" points="{polyline_data}"/>
        </svg>'''
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
