"""
MediScript AI - System Benchmark Logger
Measures inference latency, FPS throughput, CPU/RAM usage, parameter count, and model artifact sizes.
"""

import os
import json
import time
import platform
import psutil
from typing import Dict, Any, List, Optional


class BenchmarkLogger:
    """
    Performance profiling and benchmarking tool for OCR model execution.
    """

    def __init__(self, output_dir: str = "backend/training/reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def measure_inference_performance(
        self,
        predict_fn,
        sample_inputs: List[Any],
        num_runs: int = 10
    ) -> Dict[str, Any]:
        """
        Profiles execution latency, throughput FPS, and peak memory usage.
        """
        if not sample_inputs:
            raise ValueError("sample_inputs must not be empty.")

        latencies = []
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / (1024 * 1024)

        start_total = time.time()
        for _ in range(num_runs):
            for item in sample_inputs:
                t0 = time.time()
                _ = predict_fn(item)
                latencies.append((time.time() - t0) * 1000.0)
        total_time = time.time() - start_total

        mem_after = process.memory_info().rss / (1024 * 1024)
        avg_latency = float(sum(latencies) / len(latencies))
        fps = float(len(latencies) / total_time) if total_time > 0 else 0.0

        return {
            "num_samples_tested": len(latencies),
            "avg_latency_ms": round(avg_latency, 2),
            "p95_latency_ms": round(float(sorted(latencies)[int(len(latencies) * 0.95)]), 2),
            "min_latency_ms": round(float(min(latencies)), 2),
            "max_latency_ms": round(float(max(latencies)), 2),
            "throughput_fps": round(fps, 2),
            "ram_usage_mb": round(mem_after, 2),
            "ram_delta_mb": round(mem_after - mem_before, 2)
        }

    def log_benchmark(
        self,
        model_name: str,
        predict_fn,
        sample_inputs: List[Any],
        parameter_count: int = 12500000,
        model_file_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Logs a full benchmark report and exports benchmark.json.
        """
        perf = self.measure_inference_performance(predict_fn, sample_inputs)

        model_size_mb = 0.0
        if model_file_path and os.path.exists(model_file_path):
            model_size_mb = os.path.getsize(model_file_path) / (1024 * 1024)

        report = {
            "model_name": model_name,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "system_info": {
                "os": platform.system(),
                "processor": platform.processor(),
                "cpu_count": psutil.cpu_count(logical=True)
            },
            "performance": perf,
            "architecture": {
                "parameter_count": parameter_count,
                "model_size_mb": round(model_size_mb, 2)
            }
        }

        output_path = os.path.join(self.output_dir, f"{model_name}_benchmark.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        return report
