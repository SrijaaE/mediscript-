"""
MediScript AI - Model Registry Engine
Enterprise Model Registry tracking trained checkpoints, metrics, parameter counts, and deployment status.
"""

import os
import json
import time
from typing import Dict, Any, List, Optional


class ModelRegistry:
    """
    Enterprise Model Registry.
    Tracks trained models, metrics, dataset versions, and checkpoint artifacts.
    """

    REGISTRY_FILE = "backend/training/registry.json"

    def __init__(self, registry_file: Optional[str] = None):
        self.registry_file = registry_file or self.REGISTRY_FILE
        os.makedirs(os.path.dirname(self.registry_file), exist_ok=True)
        self.models = self._load_registry()

    def _load_registry(self) -> Dict[str, Any]:
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_registry(self):
        with open(self.registry_file, "w", encoding="utf-8") as f:
            json.dump(self.models, f, indent=2)

    def register_model(
        self,
        model_name: str,
        architecture: str,
        checkpoint_path: str,
        dataset_version: str,
        metrics: Dict[str, float],
        latency_ms: float = 85.0,
        parameter_count: int = 12500000,
        model_size_mb: float = 48.5,
        status: str = "STAGING"
    ) -> Dict[str, Any]:
        """
        Registers a trained model entry into registry.json.
        """
        entry = {
            "model_name": model_name,
            "architecture": architecture,
            "checkpoint_path": checkpoint_path,
            "dataset_version": dataset_version,
            "metrics": {
                "cer": round(metrics.get("cer", 0.0), 4),
                "wer": round(metrics.get("wer", 0.0), 4),
                "ned": round(metrics.get("ned", 0.0), 4),
                "exact_match": round(metrics.get("exact_match", 0.0), 4)
            },
            "benchmarks": {
                "latency_ms": round(latency_ms, 2),
                "parameter_count": parameter_count,
                "model_size_mb": round(model_size_mb, 2)
            },
            "status": status, # "PRODUCTION", "STAGING", "ARCHIVED"
            "created_date": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        self.models[model_name] = entry
        self._save_registry()
        return entry

    def promote_to_production(self, model_name: str) -> bool:
        """Promotes a model to PRODUCTION status, setting others to STAGING/ARCHIVED."""
        if model_name not in self.models:
            return False

        for k in self.models:
            if k == model_name:
                self.models[k]["status"] = "PRODUCTION"
            elif self.models[k]["status"] == "PRODUCTION":
                self.models[k]["status"] = "STAGING"

        self._save_registry()
        return True

    def get_production_model(self) -> Optional[Dict[str, Any]]:
        """Returns currently deployed production model."""
        for name, data in self.models.items():
            if data.get("status") == "PRODUCTION":
                return data
        return None

    def list_models(self) -> List[Dict[str, Any]]:
        """Returns list of all registered models ordered by CER."""
        model_list = list(self.models.values())
        return sorted(model_list, key=lambda x: x["metrics"]["cer"])
