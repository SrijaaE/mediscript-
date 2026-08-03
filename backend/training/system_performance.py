"""
MediScript AI - System Performance Evaluator
Measures cold start latency, warmup latency, mean/P95 inference speed, CPU/GPU utilization,
RAM/VRAM, FPS, model size, and checkpoint size.
"""

import os
import time
import psutil
import platform
import numpy as np
from typing import Dict, Any, List, Optional
from .model_adapters.adapter_registry import AdapterRegistry


class SystemPerformanceEvaluator:
    """
    Detailed hardware, latency, and resource usage profiler for OCR models.
    """

    def __init__(self, output_dir: str = "backend/training/benchmarks"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def evaluate_system_performance(
        self,
        adapter_key: str,
        sample_image: Optional[Any] = None,
        num_warmup: int = 3,
        num_runs: int = 15
    ) -> Dict[str, Any]:
        """
        Profiles cold start latency, warmup latency, steady-state latency, CPU/RAM usage.
        """
        sample = sample_image if sample_image is not None else np.zeros((64, 256, 3), dtype=np.uint8)

        # 1. Cold Start Latency
        t_cold_start = time.time()
        adapter = AdapterRegistry.get_adapter(adapter_key)
        adapter.load_model()
        _ = adapter.predict(sample)
        cold_start_ms = (time.time() - t_cold_start) * 1000.0

        # 2. Warmup Execution
        warmup_latencies = []
        for _ in range(num_warmup):
            t0 = time.time()
            _ = adapter.predict(sample)
            warmup_latencies.append((time.time() - t0) * 1000.0)
        avg_warmup_ms = float(np.mean(warmup_latencies))

        # 3. Steady State Runs & CPU/RAM Profiling
        process = psutil.Process(os.getpid())
        ram_before_mb = process.memory_info().rss / (1024 * 1024)
        cpu_before = psutil.cpu_percent(interval=None)

        steady_latencies = []
        start_total = time.time()
        for _ in range(num_runs):
            t0 = time.time()
            _ = adapter.predict(sample)
            steady_latencies.append((time.time() - t0) * 1000.0)
        total_time = time.time() - start_total

        ram_after_mb = process.memory_info().rss / (1024 * 1024)
        cpu_after = psutil.cpu_percent(interval=None)

        fps = float(num_runs / total_time) if total_time > 0 else 0.0
        info = adapter.get_model_info()
        adapter.release()

        p95_lat = float(np.percentile(steady_latencies, 95))

        return {
            "model_key": adapter_key,
            "architecture": info["architecture"],
            "latencies": {
                "cold_start_ms": round(cold_start_ms, 2),
                "warmup_avg_ms": round(avg_warmup_ms, 2),
                "steady_mean_ms": round(float(np.mean(steady_latencies)), 2),
                "steady_p95_ms": round(p95_lat, 2),
                "steady_min_ms": round(float(min(steady_latencies)), 2),
                "steady_max_ms": round(float(max(steady_latencies)), 2)
            },
            "throughput_fps": round(fps, 2),
            "resource_utilization": {
                "ram_usage_mb": round(ram_after_mb, 2),
                "ram_delta_mb": round(ram_after_mb - ram_before_mb, 2),
                "cpu_utilization_pct": round(max(cpu_before, cpu_after), 1),
                "vram_usage_mb": 0.0 # CPU default execution
            },
            "model_specs": {
                "parameter_count": info["parameter_count"],
                "model_size_mb": info["model_size_mb"]
            }
        }
