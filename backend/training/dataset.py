"""
MediScript AI - Prescription Dataset Loader & Splitter
Supports PyTorch Dataset interface, synthetic dataset loading, IAM/RxHand manifests, and reproducible splits.
"""

import os
import pandas as pd
import cv2
import numpy as np
import random
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Optional

# PyTorch import with fallback if not installed in target venv
try:
    import torch
    from torch.utils.data import Dataset as TorchDataset
except ImportError:
    TorchDataset = object
    torch = None


@dataclass
class DatasetConfig:
    """Configuration for prescription dataset loading and preprocessing."""
    dataset_dir: str
    manifest_file: str = "labels.csv"
    img_height: int = 64
    img_width: int = 256
    train_ratio: float = 0.8
    val_ratio: float = 0.1
    test_ratio: float = 0.1
    seed: int = 42
    in_memory_cache: bool = False


class PrescriptionDataset(TorchDataset):
    """
    Unified dataset class for handwritten prescription images & transcriptions.
    Compatible with PyTorch DataLoaders.
    """

    def __init__(
        self,
        config: DatasetConfig,
        data_df: Optional[pd.DataFrame] = None,
        augmentor=None
    ):
        self.config = config
        self.augmentor = augmentor
        self.dataset_dir = config.dataset_dir
        self.cache = {}

        if data_df is not None:
            self.df = data_df.reset_index(drop=True)
        else:
            manifest_path = os.path.join(self.dataset_dir, config.manifest_file)
            if not os.path.exists(manifest_path):
                raise FileNotFoundError(f"Manifest file not found at: {manifest_path}")

            self.df = pd.read_csv(manifest_path)

        # Standardize column names
        self.df = self._standardize_columns(self.df)

        if config.in_memory_cache:
            self._preload_cache()

    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ensures DataFrame has 'image_path' and 'text' columns regardless of raw format.
        Handles:
        1) image, medicine, dosage, frequency -> text = "medicine dosage frequency"
        2) image, label / text -> text
        """
        df = df.copy()
        cols = [c.lower() for c in df.columns]
        df.columns = cols

        if "image_path" not in df.columns:
            if "image" in df.columns:
                df["image_path"] = df["image"]
            elif "filename" in df.columns:
                df["image_path"] = df["filename"]
            else:
                df["image_path"] = df.iloc[:, 0]

        if "text" not in df.columns:
            if "label" in df.columns:
                df["text"] = df["label"]
            elif "medicine" in df.columns:
                # Combine medicine, dosage, frequency if present
                def build_text(row):
                    parts = []
                    for col in ["medicine", "dosage", "frequency"]:
                        if col in row and pd.notna(row[col]):
                            parts.append(str(row[col]))
                    return " ".join(parts) if parts else "UNKNOWN"
                df["text"] = df.apply(build_text, axis=1)
            else:
                df["text"] = df.iloc[:, 1].astype(str)

        return df

    def _preload_cache(self):
        """Preloads all images into RAM for high-throughput training."""
        for idx in range(len(self.df)):
            rel_path = self.df.iloc[idx]["image_path"]
            full_path = self._resolve_path(rel_path)
            if os.path.exists(full_path):
                img = cv2.imread(full_path)
                if img is not None:
                    self.cache[idx] = img

    def _resolve_path(self, rel_path: str) -> str:
        if os.path.isabs(rel_path):
            return rel_path
        # Check direct child or images/ subdirectory
        path1 = os.path.join(self.dataset_dir, rel_path)
        if os.path.exists(path1):
            return path1
        path2 = os.path.join(self.dataset_dir, "images", rel_path)
        if os.path.exists(path2):
            return path2
        return path1

    def __len__(self) -> int:
        return len(self.df)

    def load_image(self, idx: int) -> np.ndarray:
        if idx in self.cache:
            img = self.cache[idx].copy()
        else:
            rel_path = self.df.iloc[idx]["image_path"]
            full_path = self._resolve_path(rel_path)
            img = cv2.imread(full_path)

        if img is None:
            # Fallback black canvas if image missing
            img = np.zeros((self.config.img_height, self.config.img_width, 3), dtype=np.uint8)

        # Resize to fixed input dimensions
        img = cv2.resize(img, (self.config.img_width, self.config.img_height))
        return img

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        img = self.load_image(idx)
        text = str(self.df.iloc[idx]["text"])

        if self.augmentor is not None:
            img = self.augmentor.augment(img)

        # Normalize image to [0, 1] float tensor / array
        normalized_img = img.astype(np.float32) / 255.0

        if torch is not None:
            # Format to CHW tensor
            tensor_img = torch.tensor(normalized_img).permute(2, 0, 1)
            return {
                "image": tensor_img,
                "text": text,
                "image_path": self.df.iloc[idx]["image_path"]
            }

        return {
            "image": normalized_img,
            "text": text,
            "image_path": self.df.iloc[idx]["image_path"]
        }


def split_dataset(
    config: DatasetConfig,
    augmentor=None
) -> Tuple[PrescriptionDataset, PrescriptionDataset, PrescriptionDataset]:
    """
    Performs reproducible train / val / test dataset split.
    """
    manifest_path = os.path.join(config.dataset_dir, config.manifest_file)
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Manifest file not found at: {manifest_path}")

    df = pd.read_csv(manifest_path)

    # Set seed for 100% reproducible splitting
    np.random.seed(config.seed)
    shuffled_df = df.sample(frac=1.0, random_state=config.seed).reset_index(drop=True)

    n_total = len(shuffled_df)
    n_train = int(n_total * config.train_ratio)
    n_val = int(n_total * config.val_ratio)

    train_df = shuffled_df.iloc[:n_train]
    val_df = shuffled_df.iloc[n_train : n_train + n_val]
    test_df = shuffled_df.iloc[n_train + n_val :]

    train_ds = PrescriptionDataset(config, data_df=train_df, augmentor=augmentor)
    val_ds = PrescriptionDataset(config, data_df=val_df, augmentor=None)
    test_ds = PrescriptionDataset(config, data_df=test_df, augmentor=None)

    return train_ds, val_ds, test_ds
