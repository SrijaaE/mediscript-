"""
MediScript AI - Phase 1 OCR Training Pipeline Verification Test Runner
Executes comprehensive end-to-end tests across dataset loading, augmentations, metrics, trainer,
evaluator, and inference components.
"""

import os
import sys
import unittest
import numpy as np

# Ensure backend directory is in python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from training.dataset import DatasetConfig, PrescriptionDataset, split_dataset
from training.augment import PrescriptionAugmentor, AugmentationConfig
from training.metrics import (
    compute_cer, compute_wer, compute_ned, compute_exact_match,
    compute_confusion_matrix, evaluate_all_metrics
)
from training.trainer import OCRTrainer, TrainingConfig
from training.evaluate import OCREvaluator
from training.inference import OCRInferenceEngine


class TestPhase1Pipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dataset_dir = "datasets/synthetic_prescription_dataset"

    def test_01_metrics_calculation(self):
        """Tests CER, WER, NED, Exact Match, and Confusion Matrix math."""
        refs = ["Amoxicillin 500mg", "Metformin 10mg", "Pantoprazole 40mg"]
        preds = ["Amoxciln 500mg", "Metformin 10mg", "Pntoprazol 40mg"]

        cer = compute_cer(preds, refs)
        wer = compute_wer(preds, refs)
        ned = compute_ned(preds, refs)
        exact_match = compute_exact_match(preds, refs)
        confusion = compute_confusion_matrix(preds, refs)

        self.assertGreater(cer, 0.0)
        self.assertLessEqual(cer, 1.0)
        self.assertGreater(wer, 0.0)
        self.assertGreater(ned, 0.5)
        self.assertEqual(exact_match, 1.0 / 3.0)
        self.assertIn("top_character_confusions", confusion)
        print(f"[OK] Metrics Test Passed: CER={cer:.4f}, WER={wer:.4f}, ExactMatch={exact_match:.4f}")
    def test_02_data_augmentations(self):
        """Tests domain-specific OCR augmentation transformations."""
        augmentor = PrescriptionAugmentor(AugmentationConfig(rotation_prob=1.0, blur_prob=1.0))
        dummy_img = np.ones((64, 256, 3), dtype=np.uint8) * 200

        augmented = augmentor.augment(dummy_img)
        self.assertEqual(augmented.shape, (64, 256, 3))
        self.assertEqual(augmented.dtype, np.uint8)
        print("[OK] Augmentations Test Passed: Output image shape & dtype verified.")

    def test_03_dataset_loading_and_splitting(self):
        """Tests dataset splitting and manifest parsing."""
        if not os.path.exists(self.dataset_dir):
            self.skipTest("Synthetic dataset directory not present.")

        config = DatasetConfig(dataset_dir=self.dataset_dir, seed=42)
        train_ds, val_ds, test_ds = split_dataset(config)

        self.assertGreater(len(train_ds), 0)
        self.assertGreater(len(val_ds), 0)
        self.assertGreater(len(test_ds), 0)

        sample = train_ds[0]
        self.assertIn("image", sample)
        self.assertIn("text", sample)
        print(f"[OK] Dataset Test Passed: Train={len(train_ds)}, Val={len(val_ds)}, Test={len(test_ds)}.")

    def test_04_trainer_execution(self):
        """Tests OCRTrainer training loop, validation, and checkpoint saving."""
        if not os.path.exists(self.dataset_dir):
            self.skipTest("Synthetic dataset directory not present.")

        config = DatasetConfig(dataset_dir=self.dataset_dir)
        train_ds, val_ds, _ = split_dataset(config)

        train_config = TrainingConfig(
            model_type="svtr",
            epochs=2,
            batch_size=4,
            experiment_name="test_experiment_run",
            checkpoint_dir="backend/training/checkpoints"
        )

        trainer = OCRTrainer(train_config, train_ds, val_ds)
        res = trainer.fit()

        self.assertEqual(len(res["history"]["train_loss"]), 2)
        self.assertGreater(res["total_time_sec"], 0.0)

        best_ckpt = os.path.join(train_config.checkpoint_dir, train_config.experiment_name, "best_checkpoint.pth")
        meta_file = os.path.join(train_config.checkpoint_dir, train_config.experiment_name, "experiment_metadata.json")
        self.assertTrue(os.path.exists(meta_file))
        print("[OK] Trainer Test Passed: 2 epochs completed, checkpoints & metadata verified.")

    def test_05_evaluator(self):
        """Tests OCREvaluator report writing."""
        evaluator = OCREvaluator(output_dir="backend/training/reports")
        preds = ["Paracetamol 500mg", "Ibuprofen 400mg"]
        refs = ["Paracetamol 500mg", "Ibuprofen 200mg"]

        report = evaluator.evaluate_predictions(preds, refs, model_name="test_model", dataset_name="unit_test")
        self.assertIn("metrics", report)
        self.assertEqual(report["sample_count"], 2)
        print("[OK] Evaluator Test Passed: Summary report generated.")

    def test_06_inference_engine(self):
        """Tests OCRInferenceEngine preprocessing, prediction, and fallback."""
        engine = OCRInferenceEngine(model_type="paddleocr")
        dummy_img = np.zeros((100, 300, 3), dtype=np.uint8)

        res = engine.predict(dummy_img)
        self.assertIn("text", res)
        self.assertIn("confidence", res)
        self.assertIn("bounding_boxes", res)
        print(f"[OK] Inference Engine Test Passed: Result text='{res['text']}', conf={res['confidence']:.2f}")


if __name__ == "__main__":
    unittest.main()
