import numpy as np
import os
from typing import List, Dict, Any
import logging
from concurrent.futures import ThreadPoolExecutor
import sys

# Disable oneDNN and PIR to bypass Paddle v3 CPU bug on Windows
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["FLAGS_enable_pir_api"] = "0"

from paddleocr import PaddleOCR
from config import config

# Add cv module path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cv.adaptive_enhancement import AdaptiveEnhancement
from cv.quality_assessment import ImageQualityAssessor
from cv.recoverability_engine import RecoverabilityEngine

# Initialize the PaddleOCR model globally so it loads only once at startup.
logging.getLogger("ppocr").setLevel(logging.WARNING) # Suppress noisy paddle logs
paddle_reader = PaddleOCR(use_angle_cls=True, lang='en')

def normalize_bbox(bbox, img_w, img_h):
    if img_w == 0 or img_h == 0:
        return [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]
    
    # Clip coordinates between 0 and 1
    return [
        [max(0.0, min(1.0, float(pt[0]) / img_w)), max(0.0, min(1.0, float(pt[1]) / img_h))]
        for pt in bbox
    ]

def calculate_bbox_quality(results: List[Dict], img_w: int, img_h: int) -> float:
    """
    Evaluates fragmentation, extreme aspect ratios, and bounding box overlap.
    """
    if not results:
        return 0.0
    
    penalties = 0.0
    boxes = []
    
    for res in results:
        bbox = res["bounding_box"]
        x_coords = [pt[0] for pt in bbox]
        y_coords = [pt[1] for pt in bbox]
        
        w = max(x_coords) - min(x_coords)
        h = max(y_coords) - min(y_coords)
        boxes.append({"x1": min(x_coords), "y1": min(y_coords), "x2": max(x_coords), "y2": max(y_coords), "w": w, "h": h})
        
        if h == 0 or w == 0:
            penalties += 1.0
            continue
            
        aspect_ratio = w / float(h)
        # Highly skewed or fragmented vertical boxes usually indicate bad OCR reads
        if aspect_ratio < 0.2:
            penalties += 0.5
        elif aspect_ratio > 30.0:
            penalties += 0.5
            
    # Check for excessive fragmentation or overlap
    for i, b1 in enumerate(boxes):
        for j, b2 in enumerate(boxes):
            if i != j:
                # Check intersection
                dx = min(b1["x2"], b2["x2"]) - max(b1["x1"], b2["x1"])
                dy = min(b1["y2"], b2["y2"]) - max(b1["y1"], b2["y1"])
                if dx > 0 and dy > 0:
                    overlap_area = dx * dy
                    b1_area = b1["w"] * b1["h"]
                    if b1_area > 0 and (overlap_area / b1_area) > 0.5:
                        # High overlap (more than 50%) is heavily penalized as structural failure
                        penalties += 1.0
                        
    # Calculate average quality
    quality = max(0.0, 1.0 - (penalties / len(results)))
    return quality

def get_oqi_band(oqi: float) -> str:
    if oqi >= 0.85:
        return "EXCELLENT"
    elif oqi >= 0.70:
        return "GOOD"
    elif oqi >= 0.50:
        return "FAIR"
    else:
        return "POOR"

def calculate_oqi(results: List[Dict], img_w: int, img_h: int) -> Dict[str, Any]:
    """
    Calculates the formal OCR Quality Index (OQI).
    Returns the full breakdown and the overall score.
    """
    if not results:
        return {
            "overall_oqi": 0.0,
            "oqi_band": "POOR",
            "ocr_confidence_score": 0.0,
            "recoverability_score": 0.0,
            "bbox_quality_score": 0.0,
            "completeness_score": 0.0
        }
        
    # 1. Median OCR Confidence
    confs = [r["ocr_confidence"] for r in results]
    median_conf = float(np.median(confs)) if confs else 0.0
    
    # 2. Recoverability Ratio
    recoverable_count = 0
    total_chars = 0
    valid_chars = 0
    for r in results:
        text = r["text"]
        status = RecoverabilityEngine.assess_recoverability(text)
        if status in ["RECOVERABLE", "PARTIALLY_RECOVERABLE"]:
            recoverable_count += 1
            
        total_chars += len(text)
        valid_chars += sum(c.isalnum() for c in text)
            
    recov_ratio = recoverable_count / len(results)
    
    # 3. Completeness Proxy (density of valid chars)
    completeness = (valid_chars / total_chars) if total_chars > 0 else 0.0
    
    # 4. BBox Quality
    bbox_quality = calculate_bbox_quality(results, img_w, img_h)
    
    oqi = (
        (median_conf * config.OQI_WEIGHT_OCR) +
        (recov_ratio * config.OQI_WEIGHT_RECOVERABILITY) +
        (bbox_quality * config.OQI_WEIGHT_BBOX) +
        (completeness * config.OQI_WEIGHT_COMPLETENESS)
    )
    
    return {
        "overall_oqi": oqi,
        "oqi_band": get_oqi_band(oqi),
        "ocr_confidence_score": median_conf,
        "recoverability_score": recov_ratio,
        "bbox_quality_score": bbox_quality,
        "completeness_score": completeness
    }

def extract_text_from_regions_paddle(regions: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    """
    Processes segmented regions using PaddleOCR.
    """
    results = []
    
    for region_name, region_img in regions.items():
        if region_img is None or region_img.size == 0:
            continue
            
        img_h, img_w = region_img.shape[:2]
        ocr_output = paddle_reader.ocr(region_img)
        
        if not ocr_output or not ocr_output[0]:
            continue
            
        for line in ocr_output[0]:
            bbox, (text, confidence) = line
            clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
            norm_bbox = normalize_bbox(clean_bbox, img_w, img_h)
            
            results.append({
                "region": region_name,
                "text": text,
                "ocr_confidence": float(confidence),
                "bounding_box": clean_bbox,
                "normalized_bounding_box": norm_bbox
            })
            
    return results

def process_full_image_ocr_paddle(image: np.ndarray) -> Dict[str, Any]:
    """
    Implements Cascading OCR triggering and OQI-based branch selection.
    Returns the results, winning branch, and metadata.
    """
    # Quality Assessment
    quality = ImageQualityAssessor.assess_quality(image)
    if not quality["is_recoverable"]:
        logging.warning(f"Image rejected by Quality Assessor: {quality['rejection_reason']}")
        return {"results": [], "oqi": 0.0, "branch": "rejected", "reason": "Unrecoverable quality"}
        
    img_h, img_w = image.shape[:2]

    # Helper function to run OCR and calculate OQI
    def run_pass(img_input: np.ndarray, branch_name: str) -> Dict:
        import time
        start_t = time.time()
        ocr_output = paddle_reader.ocr(img_input)
        results = []
        
        if ocr_output and ocr_output[0]:
            for line in ocr_output[0]:
                bbox, (text, confidence) = line
                clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
                norm_bbox = normalize_bbox(clean_bbox, img_w, img_h)
                
                results.append({
                    "region": "full_page",
                    "text": text,
                    "ocr_confidence": float(confidence),
                    "bounding_box": clean_bbox,
                    "normalized_bounding_box": norm_bbox,
                    "cv_pipeline": branch_name
                })
                
        oqi_data = calculate_oqi(results, img_w, img_h)
        latency = (time.time() - start_t) * 1000
        return {"branch": branch_name, "results": results, "oqi_data": oqi_data, "latency_ms": latency}

    # 1. FAST PASS (Baseline)
    fast_pass = run_pass(image, "baseline")
    
    if fast_pass["oqi_data"]["overall_oqi"] >= config.OQI_THRESHOLD:
        logging.info(f"Cascading OCR Triggered: Fast Pass Succeeded (OQI: {fast_pass['oqi_data']['overall_oqi']:.2f})")
        return {
            "results": fast_pass["results"],
            "oqi": fast_pass["oqi_data"]["overall_oqi"],
            "oqi_breakdown": fast_pass["oqi_data"],
            "branch": "baseline",
            "reason": f"Fast Pass OQI ({fast_pass['oqi_data']['overall_oqi']:.2f}) exceeded threshold ({config.OQI_THRESHOLD}). Skipped parallel execution.",
            "latency_ms": fast_pass["latency_ms"]
        }

    # 2. PARALLEL HEAVY EXECUTION (Cascade fallback)
    logging.info(f"Cascading OCR Triggered: Fast Pass Failed (OQI: {fast_pass['oqi_data']['overall_oqi']:.2f}). Running parallel branches.")
    pipelines = AdaptiveEnhancement.get_all_pipelines()
    best_res = fast_pass
    
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(run_pass, func(image), name) 
            for name, func in pipelines.items()
        ]
        
        for future in futures:
            res = future.result()
            if res["oqi_data"]["overall_oqi"] > best_res["oqi_data"]["overall_oqi"]:
                best_res = res
                
    return {
        "results": best_res["results"],
        "oqi": best_res["oqi_data"]["overall_oqi"],
        "oqi_breakdown": best_res["oqi_data"],
        "branch": best_res["branch"],
        "reason": f"Parallel branch '{best_res['branch']}' selected for having highest OQI score ({best_res['oqi_data']['overall_oqi']:.2f}).",
        "latency_ms": best_res["latency_ms"]
    }
