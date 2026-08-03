"""
MediScript AI - Experiment Manager Engine
Creates reproducible experiment runs (exp_0001, exp_0002, ...) with metadata tracking, logging, and artifact persistence.
"""

import os
import json
import csv
import time
import subprocess
import platform
import uuid
from typing import Dict, Any, Optional
from .config_loader import ConfigLoader


class ExperimentManager:
    """
    Manages experiment directory structure, metadata recording, and metrics tracking.
    """

    def __init__(self, base_dir: str = "backend/training/experiments"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.exp_id = self._generate_next_exp_id()
        self.exp_dir = os.path.join(self.base_dir, self.exp_id)
        self.plots_dir = os.path.join(self.exp_dir, "plots")
        self.checkpoints_dir = os.path.join(self.exp_dir, "checkpoints")

        os.makedirs(self.exp_dir, exist_ok=True)
        os.makedirs(self.plots_dir, exist_ok=True)
        os.makedirs(self.checkpoints_dir, exist_ok=True)

        self.log_csv_path = os.path.join(self.exp_dir, "training_log.csv")
        self._init_csv_log()

    def _generate_next_exp_id(self) -> str:
        """Finds existing exp_XXXX directories and returns next formatted exp_XXXX id."""
        existing = [
            d for d in os.listdir(self.base_dir)
            if os.path.isdir(os.path.join(self.base_dir, d)) and d.startswith("exp_")
        ]
        if not existing:
            return "exp_0001"

        numbers = []
        for name in existing:
            try:
                num = int(name.split("_")[1])
                numbers.append(num)
            except (IndexError, ValueError):
                continue

        next_num = max(numbers) + 1 if numbers else 1
        return f"exp_{next_num:04d}"

    def _get_git_commit(self) -> str:
        """Returns current git commit hash if available."""
        try:
            res = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
            return res.stdout.strip()
        except Exception:
            return "uncommitted_workspace"

    def _init_csv_log(self):
        """Initializes CSV log header for training metrics."""
        with open(self.log_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["epoch", "train_loss", "val_loss", "val_cer", "val_wer", "val_exact_match", "timestamp"])

    def create_experiment(self, config: Dict[str, Any], dataset_version: str = "Synthetic_v1") -> Dict[str, Any]:
        """
        Saves experiment configuration and system metadata.
        """
        # Save merged config
        config_path = os.path.join(self.exp_dir, "config.yaml")
        ConfigLoader.save_config(config, config_path)

        metadata = {
            "experiment_id": self.exp_id,
            "uuid": str(uuid.uuid4()),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "git_commit": self._get_git_commit(),
            "dataset_version": dataset_version,
            "model_type": config.get("model_type", "paddleocr"),
            "optimizer": config.get("optimizer_name", "adamw"),
            "scheduler": config.get("scheduler_name", "cosine"),
            "learning_rate": config.get("learning_rate", 5e-4),
            "epochs": config.get("epochs", 20),
            "batch_size": config.get("batch_size", 16),
            "seed": config.get("seed", 42),
            "hardware": {
                "system": platform.system(),
                "machine": platform.machine(),
                "python_version": platform.python_version()
            }
        }

        meta_path = os.path.join(self.exp_dir, "metadata.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        return metadata

    def log_epoch(self, epoch: int, metrics: Dict[str, float]):
        """Logs an epoch row into training_log.csv."""
        with open(self.log_csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                epoch,
                metrics.get("train_loss", 0.0),
                metrics.get("val_loss", 0.0),
                metrics.get("val_cer", 0.0),
                metrics.get("val_wer", 0.0),
                metrics.get("val_exact_match", 0.0),
                time.strftime("%H:%M:%S")
            ])

    def save_final_metrics(self, metrics: Dict[str, Any]):
        """Saves final metrics summary JSON."""
        metrics_path = os.path.join(self.exp_dir, "metrics.json")
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)
