"""
MediScript AI - Training & Fine-Tuning Module
Package initialization for OCR model training, data augmentation, evaluation, and inference.
"""

from .dataset import PrescriptionDataset, DatasetConfig, split_dataset
from .augment import PrescriptionAugmentor, AugmentationConfig
from .metrics import compute_cer, compute_wer, compute_ned, compute_exact_match, compute_confusion_matrix
from .trainer import OCRTrainer, TrainingConfig
from .evaluate import OCREvaluator
from .inference import OCRInferenceEngine

__all__ = [
    "PrescriptionDataset",
    "DatasetConfig",
    "split_dataset",
    "PrescriptionAugmentor",
    "AugmentationConfig",
    "compute_cer",
    "compute_wer",
    "compute_ned",
    "compute_exact_match",
    "compute_confusion_matrix",
    "OCRTrainer",
    "TrainingConfig",
    "OCREvaluator",
    "OCRInferenceEngine"
]
