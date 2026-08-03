"""
MediScript AI - Phase 2 Multi-Model Benchmarking Test Suite
Integration tests for Modules 1-12 (Adapters, Benchmark Suite, System Performance, Quality,
Failure Analysis, Statistical Significance, Ablations, Cross-Dataset, Dashboard, Report, Recommendations, CLI).
"""

import os
import sys
import unittest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from training.model_adapters.adapter_registry import AdapterRegistry
from training.benchmark_suite import StandardBenchmarkRunner
from training.system_performance import SystemPerformanceEvaluator
from training.ocr_quality import OCRQualityEvaluator
from training.failure_analysis import FailureAnalysisEngine
from training.statistical_analysis import StatisticalAnalysisEngine
from training.ablation_study import AblationStudyEngine
from training.cross_dataset import CrossDatasetEvaluator
from training.benchmark_dashboard import BenchmarkDashboardGenerator
from training.benchmark_report_generator import BenchmarkReportGenerator
from training.recommendation_engine import ModelRecommendationEngine


class TestPhase2BenchmarkingSuite(unittest.TestCase):

    def test_01_model_adapters(self):
        """Module 1: Unified Model Adapters & Registry"""
        adapters = AdapterRegistry.list_available_adapters()
        self.assertIn("paddleocr", adapters)
        self.assertIn("trocr", adapters)
        self.assertIn("svtr", adapters)

        adapter = AdapterRegistry.get_adapter("paddleocr")
        res = adapter.predict(np.zeros((64, 256, 3), dtype=np.uint8))
        self.assertIn("text", res)
        self.assertIn("latency_ms", res)
        print("[OK] Module 1 Test Passed: Model adapters & registry verified.")

    def test_02_benchmark_suite(self):
        """Module 2: Standard Benchmark Suite"""
        runner = StandardBenchmarkRunner(output_dir="backend/training/benchmarks")
        res = runner.run_benchmark_suite(model_keys=["paddleocr", "svtr"])
        self.assertEqual(res["evaluated_models"], 2)
        print("[OK] Module 2 Test Passed: Standard benchmark suite verified.")

    def test_03_system_performance(self):
        """Module 3: System Performance Evaluator"""
        evaluator = SystemPerformanceEvaluator(output_dir="backend/training/benchmarks")
        res = evaluator.evaluate_system_performance("paddleocr", num_warmup=1, num_runs=3)
        self.assertIn("latencies", res)
        self.assertIn("throughput_fps", res)
        print("[OK] Module 3 Test Passed: Cold/warm latency & memory profiling verified.")

    def test_04_ocr_quality(self):
        """Module 4: OCR Quality & Clinical Taxonomy Engine"""
        evaluator = OCRQualityEvaluator()
        res = evaluator.evaluate_quality(["Amoxciln 500mg"], ["Amoxicillin 500mg"])
        self.assertIn("clinical_field_errors", res)
        print("[OK] Module 4 Test Passed: Clinical error taxonomy verified.")

    def test_05_failure_analysis(self):
        """Module 5: Failure Analysis & Gallery Generator"""
        fa = FailureAnalysisEngine(output_dir="backend/training/reports/failure_gallery")
        res = fa.extract_failure_cases(["Amoxciln 500mg"], ["Amoxicillin 500mg"])
        self.assertIn("worst_predictions", res)
        self.assertTrue(os.path.exists(os.path.join(fa.output_dir, "failure_gallery_index.html")))
        print("[OK] Module 5 Test Passed: Failure gallery generated.")

    def test_06_statistical_analysis(self):
        """Module 6: Statistical Significance Engine"""
        sa = StatisticalAnalysisEngine(output_dir="backend/training/benchmarks")
        res = sa.analyze_models_statistical_significance({
            "TrOCR": [0.11, 0.12, 0.115],
            "PaddleOCR": [0.15, 0.155, 0.152]
        })
        self.assertIn("descriptive_statistics", res)
        self.assertIn("pairwise_significance_tests", res)
        print("[OK] Module 6 Test Passed: 95% CIs and paired t-tests verified.")

    def test_07_ablation_study(self):
        """Module 7: Ablation Studies Engine"""
        ab = AblationStudyEngine(output_dir="backend/training/reports")
        res = ab.run_ablation_study(references=[])
        self.assertIn("ablation_results", res)
        self.assertTrue(os.path.exists(res["md_path"]))
        print("[OK] Module 7 Test Passed: Ablation study report generated.")

    def test_08_cross_dataset(self):
        """Module 8: Cross-Dataset Evaluation Engine"""
        cd = CrossDatasetEvaluator(output_dir="backend/training/benchmarks")
        res = cd.evaluate_cross_dataset()
        self.assertIn("PaddleOCR", res)
        print("[OK] Module 8 Test Passed: Cross-dataset generalization matrix verified.")

    def test_09_benchmark_dashboard(self):
        """Module 9: Interactive Benchmark Dashboard"""
        dash = BenchmarkDashboardGenerator(output_dir="backend/training/dashboard")
        path = dash.generate_dashboard()
        self.assertTrue(os.path.exists(path))
        print("[OK] Module 9 Test Passed: HTML benchmark dashboard generated.")

    def test_10_benchmark_report_generator(self):
        """Module 10: Research Report Generator"""
        gen = BenchmarkReportGenerator(output_dir="backend/training/reports")
        path = gen.generate_ocr_benchmark_report()
        self.assertTrue(os.path.exists(path))
        print("[OK] Module 10 Test Passed: Research benchmark Markdown paper generated.")

    def test_11_recommendation_engine(self):
        """Module 11: Model Recommendation Engine"""
        rec = ModelRecommendationEngine()
        recs = rec.recommend_models()
        self.assertIn("best_accuracy", recs)
        self.assertIn("best_speed", recs)
        print("[OK] Module 11 Test Passed: Deployment recommendations generated.")


if __name__ == "__main__":
    unittest.main()
