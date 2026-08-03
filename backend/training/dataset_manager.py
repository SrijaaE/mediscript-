"""
MediScript AI - Dataset Version Manager
Tracks dataset versions, SHA256 hashes, image counts, splits, and augmentation configs.
"""

import os
import json
import hashlib
import time
import pandas as pd
from typing import Dict, Any, Optional


class DatasetManager:
    """
    Enterprise Dataset Version Registry.
    Tracks synthetic datasets, RxHand, IAM, and custom manifests.
    """

    MANIFEST_PATH = "backend/training/datasets_manifest.json"

    def __init__(self, manifest_path: Optional[str] = None):
        self.manifest_path = manifest_path or self.MANIFEST_PATH
        os.makedirs(os.path.dirname(self.manifest_path), exist_ok=True)
        self.datasets = self._load_registry()

    def _load_registry(self) -> Dict[str, Any]:
        if os.path.exists(self.manifest_path):
            try:
                with open(self.manifest_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_registry(self):
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(self.datasets, f, indent=2)

    def _compute_file_hash(self, filepath: str) -> str:
        """Computes SHA256 hash of manifest file for reproducibility integrity."""
        if not os.path.exists(filepath):
            return "missing_file"
        hasher = hashlib.sha256()
        with open(filepath, "rb") as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()[:16]

    def register_dataset(
        self,
        version_name: str,
        dataset_dir: str,
        manifest_filename: str = "labels.csv",
        description: str = "Synthetic Prescription Dataset",
        augmentation_version: str = "v1.0"
    ) -> Dict[str, Any]:
        """
        Registers a new dataset version with metadata.
        """
        manifest_path = os.path.join(dataset_dir, manifest_filename)
        img_count = 0
        split_counts = {"train": 0, "val": 0, "test": 0}

        if os.path.exists(manifest_path):
            try:
                df = pd.read_csv(manifest_path)
                img_count = len(df)
                n_train = int(img_count * 0.8)
                n_val = int(img_count * 0.1)
                n_test = img_count - n_train - n_val
                split_counts = {"train": n_train, "val": n_val, "test": n_test}
            except Exception:
                pass

        file_hash = self._compute_file_hash(manifest_path)

        entry = {
            "version_name": version_name,
            "dataset_dir": dataset_dir,
            "manifest_file": manifest_filename,
            "description": description,
            "image_count": img_count,
            "splits": split_counts,
            "sha256_hash": file_hash,
            "augmentation_version": augmentation_version,
            "created_date": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        self.datasets[version_name] = entry
        self._save_registry()
        return entry

    def get_dataset_info(self, version_name: str) -> Optional[Dict[str, Any]]:
        """Returns details for a registered dataset version."""
        return self.datasets.get(version_name)

    def list_datasets(self) -> Dict[str, Any]:
        """Returns dictionary of all registered datasets."""
        return self.datasets
