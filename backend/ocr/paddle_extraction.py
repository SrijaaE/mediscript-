import numpy as np
import os
from typing import List, Dict, Any

# Disable oneDNN and PIR to bypass Paddle v3 CPU bug on Windows
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["FLAGS_enable_pir_api"] = "0"

from paddleocr import PaddleOCR
import logging
from concurrent.futures import ThreadPoolExecutor
import sys
import os

# Add cv module path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cv.adaptive_enhancement import AdaptiveEnhancement
from cv.quality_assessment import ImageQualityAssessor

# Initialize the PaddleOCR model globally so it loads only once at startup.
# PP-OCRv6 is used under the hood by the latest PaddleOCR package.
# use_angle_cls=True helps with rotated text.
logging.getLogger("ppocr").setLevel(logging.WARNING) # Suppress noisy paddle logs
paddle_reader = PaddleOCR(use_angle_cls=True, lang='en')

def extract_text_from_regions_paddle(regions: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    """
    Processes segmented regions using PaddleOCR and adapts the output to the standard schema.
    """
    results = []
    
    for region_name, region_img in regions.items():
        if region_img is None or region_img.size == 0:
            continue
            
        ocr_output = paddle_reader.ocr(region_img)
        
        if not ocr_output or not ocr_output[0]:
            continue
            
        # PaddleOCR returns a nested list: [[[[x,y],[x,y],[x,y],[x,y]], ('text', confidence)], ...]
        for line in ocr_output[0]:
            bbox, (text, confidence) = line
            clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
            
            results.append({
                "region": region_name,
                "text": text,
                "ocr_confidence": float(confidence),
                "bounding_box": clean_bbox
            })
            
    return results

def process_full_image_ocr_paddle(image: np.ndarray) -> List[Dict[str, Any]]:
    """
    Fallback method to process the entire image using PaddleOCR.
    Now utilizes Module 2 Adaptive Enhancement (Parallel OCR).
    """
    # Module 1: Check quality first
    quality = ImageQualityAssessor.assess_quality(image)
    if not quality["is_recoverable"]:
        logging.warning(f"Image rejected by Quality Assessor: {quality['rejection_reason']}")
        return []

    pipelines = AdaptiveEnhancement.get_all_pipelines()
    
    def run_ocr_pipeline(name: str, pipeline_func) -> dict:
        enhanced_img = pipeline_func(image)
        ocr_output = paddle_reader.ocr(enhanced_img)
        
        results = []
        avg_conf = 0.0
        
        if ocr_output and ocr_output[0]:
            total_conf = 0.0
            for line in ocr_output[0]:
                bbox, (text, confidence) = line
                clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
                
                results.append({
                    "region": "full_page",
                    "text": text,
                    "ocr_confidence": float(confidence),
                    "bounding_box": clean_bbox,
                    "cv_pipeline": name
                })
                total_conf += float(confidence)
            if len(results) > 0:
                avg_conf = total_conf / len(results)
                
        return {"name": name, "results": results, "avg_conf": avg_conf}

    best_results = []
    best_conf = 0.0

    # Execute in parallel to save latency
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(run_ocr_pipeline, name, func) 
            for name, func in pipelines.items()
        ]
        
        for future in futures:
            res = future.result()
            if res["avg_conf"] > best_conf:
                best_conf = res["avg_conf"]
                best_results = res["results"]

    return best_results
