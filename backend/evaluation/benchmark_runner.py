import time
import psutil
from rapidfuzz.distance import Levenshtein
from typing import List, Dict

class BenchmarkRunner:
    """
    Module 7: Benchmark Framework
    Evaluates CER, WER, Precision, Recall, Latency, and Memory of the Tier-1 Pipeline.
    """
    
    @staticmethod
    def _calculate_cer(reference: str, hypothesis: str) -> float:
        if not reference:
            return 1.0 if hypothesis else 0.0
        return Levenshtein.distance(reference.lower(), hypothesis.lower()) / max(len(reference), 1)

    @staticmethod
    def _calculate_wer(reference: str, hypothesis: str) -> float:
        ref_words = reference.lower().split()
        hyp_words = hypothesis.lower().split()
        if not ref_words:
            return 1.0 if hyp_words else 0.0
        
        # Simple word-level edit distance
        matrix = [[0] * (len(hyp_words) + 1) for _ in range(len(ref_words) + 1)]
        for i in range(len(ref_words) + 1): matrix[i][0] = i
        for j in range(len(hyp_words) + 1): matrix[0][j] = j
            
        for i in range(1, len(ref_words) + 1):
            for j in range(1, len(hyp_words) + 1):
                cost = 0 if ref_words[i-1] == hyp_words[j-1] else 1
                matrix[i][j] = min(matrix[i-1][j] + 1,      # Deletion
                                   matrix[i][j-1] + 1,      # Insertion
                                   matrix[i-1][j-1] + cost) # Substitution
                                   
        return matrix[len(ref_words)][len(hyp_words)] / len(ref_words)

    @staticmethod
    def evaluate_batch(dataset: List[Dict[str, str]], processing_func) -> dict:
        """
        Runs a benchmark over a dataset of {"image_path": str, "ground_truth": str}
        """
        results = {
            "total_images": len(dataset),
            "cer_avg": 0.0,
            "wer_avg": 0.0,
            "latency_avg_ms": 0.0,
            "review_required_rate": 0.0,
            "peak_memory_mb": 0.0,
            "exact_match_accuracy": 0.0,
            "fast_pass_hit_rate": 0.0
        }
        
        if not dataset:
            return results
            
        total_cer = 0.0
        total_wer = 0.0
        total_latency = 0.0
        review_required_count = 0
        exact_matches = 0
        fast_pass_hits = 0
        
        process = psutil.Process()
        start_mem = process.memory_info().rss
        
        for item in dataset:
            start_time = time.time()
            
            # Execute pipeline
            output = processing_func(item["image_path"])
            
            latency = (time.time() - start_time) * 1000
            total_latency += latency
            
            # Assuming output returns a list of MedicineEntity dicts
            final_med = ""
            status = "REVIEW_REQUIRED"
            if output and "medicines" in output and len(output["medicines"]) > 0:
                med = output["medicines"][0]
                final_med = med.get("validated_name", "") or ""
                status = med.get("status", "REVIEW_REQUIRED")
                ocr_metadata = med.get("ocr_metadata", {})
                if ocr_metadata and ocr_metadata.get("winning_branch") == "baseline":
                    fast_pass_hits += 1
                
            if status == "REVIEW_REQUIRED":
                review_required_count += 1
                
            ground_truth = item["ground_truth"]
            
            if ground_truth.lower() == final_med.lower():
                exact_matches += 1
                
            total_cer += BenchmarkRunner._calculate_cer(ground_truth, final_med)
            total_wer += BenchmarkRunner._calculate_wer(ground_truth, final_med)
            
        end_mem = process.memory_info().rss
        peak_mem_mb = (end_mem - start_mem) / (1024 * 1024)
        
        results["cer_avg"] = total_cer / len(dataset)
        results["wer_avg"] = total_wer / len(dataset)
        results["latency_avg_ms"] = total_latency / len(dataset)
        results["review_required_rate"] = review_required_count / len(dataset)
        results["exact_match_accuracy"] = exact_matches / len(dataset)
        results["peak_memory_mb"] = peak_mem_mb
        results["fast_pass_hit_rate"] = fast_pass_hits / len(dataset)
        
        return results
