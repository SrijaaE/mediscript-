"""
MediScript AI - Phase 1.5 Verification Test Suite
Automated integration tests for Modules 1-12 (Configs, Experiments, Dataset Versions, Model Registry,
Error Analysis, Visualizations, Benchmarks, Hyperparameter Search, Reports, Dashboard, Multi-Model Benchmarks, CLI).
"""

import os
import sys
import unittest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from training.config_loader import ConfigLoader
from training.experiment_manager import ExperimentManager
from training.dataset_manager import DatasetManager
from training.model_registry import ModelRegistry
from training.error_analysis import ErrorAnalysisEngine
from training.visualization import VisualizationEngine
from training.benchmark_logger import BenchmarkLogger
from training.report_generator import ReportGenerator
from training.dashboard_generator import DashboardGenerator
from training.benchmark_runner import MultiModelBenchmarkRunner


class TestPhase1_5Suite(unittest.TestCase):

    def test_01_config_loader(self):
        """Module 1: YAML Config Loader"""
        cfg = ConfigLoader.get_full_config("paddleocr", {"custom_flag": True})
        self.assertIn("learning_rate", cfg)
        self.assertEqual(cfg["custom_flag"], True)
        print("[OK] Module 1 Test Passed: Configuration loader verified.")

    def test_02_experiment_manager(self):
        """Module 2: Experiment Manager"""
        mgr = ExperimentManager(base_dir="backend/training/experiments")
        meta = mgr.create_experiment({"model_type": "trocr"}, dataset_version="Synthetic_v1")
        self.assertIn("experiment_id", meta)
        mgr.log_epoch(1, {"train_loss": 0.5, "val_loss": 0.4, "val_cer": 0.15})
        print(f"[OK] Module 2 Test Passed: Created experiment '{meta['experiment_id']}'.")

    def test_03_dataset_manager(self):
        """Module 3: Dataset Version Manager"""
        ds_mgr = DatasetManager(manifest_path="backend/training/test_datasets_manifest.json")
        entry = ds_mgr.register_dataset(
            version_name="Synthetic_v1",
            dataset_dir="datasets/synthetic_prescription_dataset",
            description="Synthetic Test Dataset"
        )
        self.assertEqual(entry["version_name"], "Synthetic_v1")
        print("[OK] Module 3 Test Passed: Dataset version registered.")

    def test_04_model_registry(self):
        """Module 4: Model Registry"""
        reg = ModelRegistry(registry_file="backend/training/test_registry.json")
        entry = reg.register_model(
            model_name="exp_0001_svtr",
            architecture="SVTR",
            checkpoint_path="backend/training/checkpoints/exp_0001/best.pth",
            dataset_version="Synthetic_v1",
            metrics={"cer": 0.12, "wer": 0.28, "exact_match": 0.52}
        )
        self.assertEqual(entry["model_name"], "exp_0001_svtr")
        promoted = reg.promote_to_production("exp_0001_svtr")
        self.assertTrue(promoted)
        print("[OK] Module 4 Test Passed: Model registry entry created & promoted.")

    def test_05_error_analysis(self):
        """Module 5: Error Analysis Engine"""
        engine = ErrorAnalysisEngine()
        preds = ["Amoxciln 500mg", "Metformin 10mg", "Pantoprazole 40mg"]
        refs = ["Amoxicillin 500mg", "Metformin 10mg", "Pantoprazole 20mg"]

        res = engine.analyze(preds, refs)
        self.assertEqual(res["total_samples"], 3)
        self.assertIn("error_categories", res)
        print("[OK] Module 5 Test Passed: Error taxonomy breakdown verified.")

    def test_06_visualization_engine(self):
        """Module 6: Visualization Engine"""
        viz = VisualizationEngine(output_dir="backend/training/plots")
        history = {"train_loss": [0.8, 0.5, 0.3], "val_loss": [0.9, 0.6, 0.4], "val_cer": [0.3, 0.2, 0.1]}
        saved = viz.plot_training_history(history, prefix="unit_test")
        self.assertGreater(len(saved), 0)
        print("[OK] Module 6 Test Passed: Plots generated successfully.")

    def test_07_benchmark_logger(self):
        """Module 7: Benchmark Logger"""
        logger = BenchmarkLogger(output_dir="backend/training/reports")
        dummy_predict = lambda x: {"text": "DUMMY"}
        res = logger.log_benchmark("unit_test_model", dummy_predict, sample_inputs=[np.zeros((10, 10))])
        self.assertIn("performance", res)
        print("[OK] Module 7 Test Passed: System benchmark logged.")

    def test_08_report_generator(self):
        """Module 9: Research Report Generator"""
        gen = ReportGenerator(output_dir="backend/training/reports")
        cfg = {"model_type": "trocr", "dataset_name": "Synthetic_v1"}
        metrics = {"cer": 0.12, "wer": 0.25, "exact_match": 0.50}
        filepath = gen.generate_experiment_report("exp_test", cfg, metrics)
        self.assertTrue(os.path.exists(filepath))
        print("[OK] Module 9 Test Passed: Research Markdown report generated.")

    def test_09_dashboard_generator(self):
        """Module 10: HTML Research Dashboard Generator"""
        dash = DashboardGenerator(output_dir="backend/training/dashboard")
        html_file = dash.generate_dashboard()
        self.assertTrue(os.path.exists(html_file))
        print("[OK] Module 10 Test Passed: HTML Research Dashboard generated.")

    def test_10_multi_model_benchmark_runner(self):
        """Module 11: Multi-Model Benchmark Suite"""
        runner = MultiModelBenchmarkRunner(output_dir="backend/training/benchmarks")
        res = runner.benchmark_all_models(references=[])
        self.assertIn("results", res)
        self.assertTrue(os.path.exists(res["md_path"]))
        print("[OK] Module 11 Test Passed: Multi-model comparison suite verified.")


if __name__ == "__main__":
    unittest.main()
